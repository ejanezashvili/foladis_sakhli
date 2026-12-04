# D-27 undo for chosen main tasks: takes off the people the rule put on from the steps and switches
# the rule off for those tasks (they work as before 19.0.1.201.0).
# Odoo shell: put the numbers in NUMBERS (or a department name in PROJECT), run, check the output.
#   sudo -u odoo /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < revert_step_assignees.py
NUMBERS = []      # e.g. ['ADM-0132', 'FIN-CHA-0005']
PROJECT = ''      # e.g. 'ფინანსები' - every main task of this department that has rows in the log
DRY_RUN = True    # False = really undo

Task = env['project.task'].sudo()
Log = env['steelhouse.task.step.assignee'].sudo()
tasks = Task.search([('sh_number', 'in', NUMBERS)]) if NUMBERS else Task.browse()
if PROJECT:
    tasks |= Log.search([('task_id.project_id.name', '=', PROJECT)]).task_id
for t in tasks:
    print('TASK', t.sh_number, '|', t.name, '| from steps:', Log.search([('task_id', '=', t.id)]).user_id.mapped('name'))
if DRY_RUN:
    print('DRY RUN - nothing changed; set DRY_RUN = False')
else:
    print('DONE', tasks._sh_step_assignees_revert())
    env.cr.commit()
