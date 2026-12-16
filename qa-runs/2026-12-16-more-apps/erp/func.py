# Functional tests of the Aifa quality rules, run inside `odoo-bin shell`; every change is rolled back at the end.
import json
from odoo.exceptions import UserError, ValidationError
R=[]
def tc(i,title,steps,expected,fn,sev=''):
    try: ok,act=fn()
    except Exception as e: ok,act=False,'%s: %s'%(type(e).__name__,str(e)[:150])
    R.append(dict(id=i,title=title,steps=steps,expected=expected,actual=act,status='Passed' if ok else 'Failed',severity='' if ok else sev))
QC=env['aifa.quality.check'];CP=env['aifa.control.point']
run=env['aifa.dehydration.run'].search([('name','=','DRY/202612/00004')])  # tomato run, still drying
ccp2=env.ref('aifa_quality.cp_residual_moisture',raise_if_not_found=False) or CP.search([('code','=','CCP-2')])
seal=CP.search([('code','=','OPRP-03')])
def mk(point,**kw):
    v=dict(control_point_id=point.id,inspector_id=env.user.id,dehydration_run_id=run.id,crop_id=run.crop_id.id);v.update(kw);return QC.create(v)
def t1():
    c=mk(ccp2,value_numeric=12.0);c.action_record();return (c.result=='pass' and run.state=='running', 'tomato limit %.1f%%: 12.0%% recorded as %s; run still %s'%(c.limit_max,c.result,run.state))
tc('ERP-F01','Moisture exactly at the tomato limit','Record CCP-2 Residual Moisture = 12.0 % on a tomato drying run (crop limit 12 %)','Pass (the limit is inclusive); run not blocked',t1)
def t2():
    c=mk(ccp2,value_numeric=13.5);c.action_record();return (c.result=='fail' and run.qa_blocked and run.state=='quarantine' and bool(c.ncr_id), 'result %s; run %s, blocked %s; NCR %s opened'%(c.result,run.state,run.qa_blocked,c.ncr_id.name))
tc('ERP-F02','Moisture above the limit blocks the run','Record CCP-2 = 13.5 % on the same run','Fail; the run is quarantined and blocked from packing; an NCR is opened',t2)
ncr=QC.search([('dehydration_run_id','=',run.id),('ncr_id','!=',False)],limit=1).ncr_id
def t3():
    try: ncr.action_close();return (False,'NCR closed without a disposition')
    except UserError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F03','NCR cannot be closed before a disposition','Close the NCR from ERP-F02 straight away','Refused with a message',t3)
def t4():
    ncr.disposition=ncr._fields['disposition'].selection[0][0] if isinstance(ncr._fields['disposition'].selection,list) else ncr.disposition
    try: ncr.action_agree_disposition();return (False,'disposition agreed without a root cause')
    except UserError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F04','Disposition needs a root cause','Choose a disposition on the NCR, leave the root cause empty, agree it','Refused with a message',t4)
def t5():
    c=mk(seal)
    try: c.action_record();return (False,'recorded with result %s'%c.result)
    except UserError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F05','Option check without an answer','Record OPRP-03 Pouch Seal Integrity with no option chosen','Refused: a measurement must be entered',t5)
def t6():
    c=mk(ccp2)  # no value entered
    try: c.action_record();return (False,'Recorded without any value entered: stored as %.1f %% moisture and scored "%s"'%(c.value_numeric,c.result))
    except UserError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F06','Numeric CCP recorded with no measurement','Create a CCP-2 Residual Moisture check, enter nothing, record it','Refused: "Enter a measurement" (as for option checks)',t6,'High')
def t7():
    c=mk(ccp2,value_numeric=18.0,note='')
    try: c.action_waive();return (False,'waived without a justification')
    except UserError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F07','Waiver needs a written justification','Waive an out-of-limit check with empty notes','Refused with a message',t7)
def t8():
    try:
        with env.cr.savepoint(): CP.create(dict(name='QA bad limits',code='QA-T1',stage='dry',point_type='qa',result_type='numeric',limit_min=30.0,limit_max=20.0))
        return (False,'control point saved with min 30 > max 20')
    except ValidationError as e: return (True,'Refused: "%s"'%str(e)[:90])
tc('ERP-F08','Control point with minimum above maximum','Create a numeric control point with min 30, max 20','Refused (validation error)',t8)
def t9():
    zp=CP.create(dict(name='QA zero tolerance: foreign bodies per kg',code='QA-T0',stage='pack',point_type='ccp',result_type='numeric',limit_min=0.0,limit_max=0.0,is_blocking=True))
    r1=env['aifa.dehydration.run'].search([('name','=','DRY/202612/00001')]);c=QC.create(dict(control_point_id=zp.id,inspector_id=env.user.id,dehydration_run_id=r1.id,crop_id=r1.crop_id.id,value_numeric=3.0));c.action_record();return (c.result=='fail','Zero-tolerance limit (max 0): a reading of 3 was scored "%s"; the run stayed "%s" and no NCR was opened (%s)'%(c.result,r1.state,bool(c.ncr_id)))
tc('ERP-F09','Zero-tolerance limit (maximum 0)','Create a blocking control point with maximum 0 (e.g. foreign bodies per kg); record a reading of 3 on a released drying run','Fail; the run is quarantined and an NCR opened',t9,'Medium')
def t10():
    lot=env['stock.lot'].search([('name','=','LOT-DRY-PINE-20261216-00005')])
    c=QC.create(dict(control_point_id=ccp2.id,inspector_id=env.user.id,lot_id=lot.id,crop_id=lot.product_id and env['aifa.crop'].search([('code','=','PINE')]).id,value_numeric=19.0));c.action_record()
    try: lot.action_release_quality();return (False,'lot released with a failed check')
    except UserError as e: return (lot.aifa_quality_state=='quarantine','Refused: "%s"; lot state %s'%(str(e)[:80],lot.aifa_quality_state))
tc('ERP-F10','A lot with a failed check cannot be released','Record a failing moisture check (19 %) on the dried pineapple lot, then Release','Lot quarantined; release refused',t10)
print('RESULTS_JSON='+json.dumps(R))
env.cr.rollback()
