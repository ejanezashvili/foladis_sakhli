"""Everyone sees the tasks of the departments he works in (D-42, owner 2026-12-09).

Adds departments to "დავალებების ხილვა" -> „დეპარტამენტები“ (res.users.sh_see_department_ids, task_visibility.py)
- nothing is taken away: people, subordinates, "ყველა დავალებას ხედავს" and departments already set stay.

Input: /tmp/sh_dept_plan.json, made from the client's Excel „თანამშრომლების სია“ (not kept in git - personal data):
    {"<employee name>": {"depts": ["ფოლადის სახლი / ბადეების საწარმო", ...]}, ...}
    "email" (optional) finds the person when the name in Odoo is written differently.
A department is the whole one (its sub-departments included). Where Excel and Odoo put a person in different
departments, the plan lists both.

Run in the Odoo shell on the server (re-running sets the same values):
    sudo -u odoo odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < setup_department_visibility.py
DRY = True prints the plan and how many tasks each person would see, and changes nothing.
"""
import json

DRY = True
PLAN = '/tmp/sh_dept_plan.json'

plan = json.load(open(PLAN, encoding='utf-8'))
Employee = env['hr.employee'].sudo()
Department = env['hr.department'].sudo()
Task = env['project.task']
by_name = {d.complete_name: d for d in Department.search([])}
missing, bad_dept, changes = [], set(), []


for name, row in sorted(plan.items()):
    emp = Employee.search([('name', '=', name), ('user_id', '!=', False)], limit=1)
    if not emp and row.get('email'):
        emp = Employee.search([('user_id', '!=', False), '|', ('work_email', '=ilike', row['email']),
                               ('user_id.login', '=ilike', row['email'])], limit=1)
    if not emp:
        missing.append(name)
        continue
    user = emp.user_id
    want = Department
    for full in row['depts']:
        if full in by_name:
            want |= by_name[full]
        else:
            bad_dept.add(full)
    add = want - user.sh_see_department_ids
    if not add or user.sh_see_all_tasks:
        continue
    before = Task.with_user(user).search_count([])
    changes.append((user, add, before))

print('people to change:', len(changes))
for user, add, before in changes:
    user.write({'sh_see_department_ids': [(4, d.id) for d in add]})
    env.flush_all()
    env.invalidate_all()
    after = Task.with_user(user).search_count([])
    print('  %s | + %s | tasks %s -> %s' % (user.name, ', '.join(add.mapped('name')), before, after))
print('not found (no user):', missing)
print('unknown departments:', sorted(bad_dept))
if not DRY:
    env.cr.commit()
    print('COMMITTED')
else:
    env.cr.rollback()
    print('DRY RUN - nothing changed')
