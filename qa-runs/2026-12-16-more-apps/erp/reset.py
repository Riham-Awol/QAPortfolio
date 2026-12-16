c=env['aifa.collection.centre'].search([('code','=','AMC01')]);c.warehouse_id=False
fa=env['res.users'].search([('login','=','qa.fieldagent')]);c.agent_ids=[(3,fa.id)];fa.email='qa.fieldagent@example.com'
env['aifa.field.purchase'].search([('client_ref','like','qa-')]).unlink() if False else None
env.cr.commit();print('RESET',c.warehouse_id.id)
