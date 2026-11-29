"""One-off (D-18): open sequence steps that stand in a department their main responsible does not
belong to are moved to his department (rule: addons/steelhouse_task_flow/models/task_department.py).
Numbers are not changed. Closed steps are left where they are.

    sudo -u odoo odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < move_steps_to_responsible_department.py

Dry run by default (prints what would move, rolls back). To save: put the line `SAVE = True`
in a temporary copy. A saved run writes task id / old board id to UNDO for a way back.
"""
from collections import Counter

SAVE = False
UNDO = '/tmp/sh_moved_steps.csv'

Task = env['project.task'].sudo()
steps = Task.search([('sh_is_step', '=', True), ('is_template', '=', False), ('sh_responsible_id', '!=', False),
                     ('project_id.sh_is_department', '=', True), ('state', 'not in', ('1_done', '1_canceled'))])
before = {t.id: (t.project_id, t.sh_number, t.stage_id, t.sh_phase) for t in steps}
moved = steps.with_context(sh_no_log=True, mail_notrack=True, tracking_disable=True)._sh_follow_responsible()
env.flush_all()
pairs = Counter()
changed = []
for t in moved:
    old, number, stage, phase = before[t.id]
    pairs[(old.name, t.project_id.name)] += 1
    if (t.sh_number, t.stage_id, t.sh_phase) != (number, stage, phase):
        changed.append((t.id, number, t.sh_number, stage.name, t.stage_id.name, phase, t.sh_phase))
print('open steps: %s | moved: %s' % (len(steps), len(moved)))
for (old, new), n in sorted(pairs.items(), key=lambda x: -x[1]):
    print('  %3d  %s  ->  %s' % (n, old, new))
print('number / stage / phase changed by the move:', changed or 'none')
if SAVE:
    with open(UNDO, 'w') as f:
        f.write(''.join('%s,%s\n' % (t.id, before[t.id][0].id) for t in moved))
    env.cr.commit()
    print('SAVED; undo list:', UNDO)
else:
    env.cr.rollback()
    print('DRY RUN - rolled back')
