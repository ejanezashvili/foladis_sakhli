"""D-45: the column „შეჩერებული“ - on the boards (sh_phase 'hold') and in everyone's „ჩემი დავალებები“."""
from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    # the stored column of the tasks already on hold (was "მუშავდება")
    cr.execute("""UPDATE project_task t SET sh_phase = 'hold' FROM project_task_type s
                  WHERE t.stage_id = s.id AND s.sh_kind = 'on_hold'""")
    Task = env['project.task']
    for user in env['project.task.type'].search([('user_id', '!=', False)]).user_id:
        Task._sh_personal_hold_stage(user)
    Task.with_context(active_test=False).search([('stage_id.sh_kind', '=', 'on_hold')])._sh_personal_to_hold()
