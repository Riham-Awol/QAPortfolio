c=env['aifa.collection.centre'].search([('code','=','AMC01')])
c.warehouse_id=env['stock.warehouse'].search([('company_id','=',env.company.id)],limit=1)
fa=env['res.users'].search([('login','=','qa.fieldagent')]);c.agent_ids=[(4,fa.id)]
env.cr.commit();print('WA',c.code,c.warehouse_id.name)
print('WA fk',[n for n,f in env['aifa.field.purchase.line']._fields.items() if f.type=='many2one' and f.comodel_name=='aifa.field.purchase'])
