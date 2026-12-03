"""SAL-0022 „დღის დასაწყისში ... შესრულების კონტროლი“ (sales board, repeating, a sequence of 2 steps) - every person of the sales team gets
his own copy; the existing one stays with ალეკო ბერინაშვილი only (owner, in chat, 2026-12-04; D-25: a step has
one assignee).

Run in the Odoo shell on the server (take a backup first):

    sudo -u odoo odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < assign_sales_control.py

What it does:
- the source task (repeating main task named SOURCE on the sales board) and its open occurrences: main task and
  steps get KEEP as the only assignee and main responsible;
- for every other person of PEOPLE: a new repeating main task with the same name, description, priority,
  repeat settings and the same steps (one after another, each with the source step's name and description);
  the person is the only assignee and the main responsible of the main task and of every step;
- reviewers („შემმოწმებლები“) of the main task and of every step, the source included: the reviewers of the
  source's second step (owner, 2026-12-04). Work starts today; the deadline is as far from the start as on the source.

People are found by the employee's name (ALIASES: the name in Odoo when it differs); a name that is not found,
or has no active user, is printed and the run stops before anything is changed.
Idempotent: a person who already does a repeating SOURCE task on the board is skipped.
MODE: 'dry' prints the plan; 'rehearse' changes, prints and rolls back; 'save' changes and keeps.
"""
MODE = 'dry'

SOURCE_NUMBER = 'SAL-0022'  # the repeating main task
SOURCE = 'დღის დასაწყისში გუნდის თითოეულ წევრზე დღის დავალებების გაცემა და შესრულების კონტროლი'
BOARD = 'გაყიდვების განყოფილება'
KEEP = 'ალეკო ბერინაშვილი'
PEOPLE = [
    'ნანა ინდუაშვილი', 'ალეკო ბერინაშვილი', 'გვანცა გელაშვილი', 'თეონა ნიქაბაძე',
    'ნანა სოლომონაშვილი', 'ნანა მჟავანაძე', 'ლევან ფირცხალაშვილი', 'გიორგი ვაშაკიძე', 'გიორგი ტაბლიაშვილი',
    'მერი ბუიძე', 'მინდია კუპრეიშვილი', 'რამაზ ცხვედაშვილი',
]
# not here: ლექსო ივანიშვილი (in Odoo "ალიკო ივანიშვილი", archived employee, no active user - 2026-12-04);
# add him back and run again when his account is active (a person who already has a copy is skipped)
# name in the list -> name of the employee in Odoo (only where they differ; from deploy/setup_training_sales.py)
ALIASES = {'ალეკო ბერინაშვილი': 'ალექსანდრე ბერინაშვილი', 'ლევან ფირცხალაშვილი': 'ლევან ფირცხალაიშვილი',
           'რამაზ ცხვედაშვილი': 'რამაზ ცხვედიაშვილი', 'ლექსო ივანიშვილი': 'ალიკო ივანიშვილი'}

from odoo import fields

CTX = dict(sh_flow_internal=True, tracking_disable=True, mail_create_nolog=True,
           mail_auto_subscribe_no_notify=True, mail_notrack=True)
Task = env['project.task'].sudo().with_context(**CTX)
CLOSED = ('1_done', '1_canceled')

# --- people
user, problems = {}, []
for name in PEOPLE:
    odoo_name = ALIASES.get(name, name)
    found = env['hr.employee'].sudo().with_context(active_test=False).search([('name', '=', odoo_name)])
    if len(found) != 1:
        problems.append('%s: %d employees named "%s"' % (name, len(found), odoo_name))
    elif not found.active or not found.user_id or not found.user_id.active:
        problems.append('%s: archived employee or no active user (%s)' % (name, found.user_id.login or '-'))
    else:
        user[name] = found.user_id
        print('  %-22s | %-35s | %s' % (name, found.department_id.complete_name or '-', found.user_id.login))
if problems:
    print('STOP - fix the names (ALIASES) or remove the person, and run again:')
    for p in problems:
        print('  ', p)
    raise SystemExit
keep = user[KEEP]

# --- source
project = env['project.project'].sudo().search([('sh_is_department', '=', True), ('name', '=', BOARD)])
assert len(project) == 1, 'board not found / not unique: %s' % project.mapped('name')
source = Task.search([('project_id', '=', project.id), ('sh_number', '=', SOURCE_NUMBER), ('name', '=', SOURCE),
                      ('sh_repeat', '=', True), ('is_template', '=', False), ('sh_is_step', '=', False)])
print('source:', [(t.sh_number, t.user_ids.mapped('name')) for t in source])
mine = source.filtered(lambda t: keep in t.user_ids)
assert len(mine) == 1, 'expected one repeating "%s" with %s, found %d' % (SOURCE, KEEP, len(mine))
source = mine


def chain_order(main):
    """The steps of `main` in the order of the sequence (the one with no step before it first)."""
    left, ordered = main._sh_all_previous(), Task.browse()
    while left:
        nxt = left.filtered(lambda t: not (t.depend_on_ids & left))
        assert nxt, 'the steps of %s form a loop' % main.sh_number
        ordered |= nxt.sorted('id')
        left -= nxt
    return ordered


steps = chain_order(source)
stage = project.type_ids.filtered(lambda s: s.sh_kind == 'new')[:1]
assert stage, 'no first stage on the board'
print('source %s | every %s %s | start %s | due %s | does %s | responsible %s | checks %s' % (
    source.sh_number, source.sh_repeat_interval, source.sh_repeat_unit, source.sh_repeat_start,
    source.date_deadline, source.user_ids.mapped('name'), source.sh_responsible_id.name,
    source.reviewer_ids.mapped('name')))
for s in steps:
    print('    step %s | %s | %s | does %s | checks %s' % (
        s.sh_number, s.name, s.state, s.user_ids.mapped('name'), s.reviewer_ids.mapped('name')))
assert all(len(s.depend_on_ids & steps) <= 1 for s in steps), 'the steps are not one after another'
assert len(steps) >= 2, 'the source has fewer than 2 steps'
reviewers = steps[1].reviewer_ids
assert reviewers, 'the second step has no reviewer'
print('REVIEWERS for all (from step 2):', reviewers.mapped('name'))

# --- 1. the source and its open occurrences: KEEP only
occurrences = Task.search([('sh_repeat_origin_id', '=', source.id), ('state', 'not in', CLOSED)])
trim = Task.browse()
for main in source | occurrences:
    for t in main | main._sh_all_previous():
        if t.state not in CLOSED and (t.user_ids != keep or t.sh_responsible_id != keep
                                      or t.reviewer_ids != reviewers):
            trim |= t
print('KEEP %s on %d tasks:' % (KEEP, len(trim)))
for t in trim:
    print('    %s | %s | was %s / %s / checks %s' % (t.sh_number, t.name, t.user_ids.mapped('name'),
                                                   t.sh_responsible_id.name, t.reviewer_ids.mapped('name')))

# --- 2. a copy for every other person
others = [n for n in PEOPLE if n != KEEP]
already = Task.search([('project_id', '=', project.id), ('name', '=', SOURCE), ('sh_repeat', '=', True),
                       ('is_template', '=', False), ('sh_is_step', '=', False), ('id', '!=', source.id)])
today = fields.Date.context_today(Task)
start_day = (source.sh_work_start or (source.create_date and source.create_date.date()) or today)
span = source.date_deadline and (source.date_deadline - fields.Datetime.to_datetime(start_day))
todo = []
for name in others:
    if already.filtered(lambda t: user[name] in t.user_ids):
        print('SKIP (already has one):', name)
    else:
        todo.append(name)
print('NEW copies (%d): %s' % (len(todo), ', '.join(todo)))

if MODE == 'dry':
    print('DRY - nothing was changed')
    raise SystemExit

for t in trim:
    t.write({'user_ids': [(6, 0, keep.ids)], 'sh_responsible_id': keep.id, 'reviewer_ids': [(6, 0, reviewers.ids)]})

created = Task.browse()
for name in todo:
    u = user[name]
    common = {'project_id': project.id, 'stage_id': stage.id, 'user_ids': [(6, 0, u.ids)],
              'sh_responsible_id': u.id, 'sh_work_start': today,
              'date_deadline': span is not False and fields.Datetime.to_datetime(today) + span or False}
    previous = Task.browse()
    for s in steps:
        previous = Task.create(dict(common, name=s.name, description=s.description, priority=s.priority,
                                    reviewer_ids=[(6, 0, reviewers.ids)],
                                    depend_on_ids=[(6, 0, previous.ids)]))
        if previous.depend_on_ids:
            previous.write({'state': '04_waiting_normal'})
    created |= Task.create(dict(
        common, name=source.name, description=source.description, priority=source.priority,
        reviewer_ids=[(6, 0, reviewers.ids)], depend_on_ids=[(6, 0, previous.ids)],
        sh_repeat=True, sh_repeat_interval=source.sh_repeat_interval, sh_repeat_unit=source.sh_repeat_unit,
        sh_repeat_start=source.sh_repeat_start, sh_repeat_until_type=source.sh_repeat_until_type,
        sh_repeat_until=source.sh_repeat_until))
    env.flush_all()

env.flush_all()
for task in source | created:
    task.invalidate_recordset()
    print('%s | %s | next %s | due %s | does %s | responsible %s | checks %s' % (
        task.sh_number, task.name, task.sh_repeat_next, task.date_deadline, task.user_ids.mapped('name'),
        task.sh_responsible_id.name, task.reviewer_ids.mapped('name')))
    for s in chain_order(task):
        print('      step %s | %s | %s | does %s | checks %s' % (
            s.sh_number, s.name, s.state, s.user_ids.mapped('name'), s.reviewer_ids.mapped('name')))
if MODE == 'save':
    env.cr.commit()
    print('SAVED')
else:
    env.cr.rollback()
    print('%s - nothing was changed' % MODE.upper())
