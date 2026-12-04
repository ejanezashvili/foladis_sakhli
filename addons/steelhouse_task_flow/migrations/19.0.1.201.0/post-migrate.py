from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """D-27: the people of the steps are put on the open main tasks once (source "backfill");
    every one is written in steelhouse.task.step.assignee, so it can be undone per task."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    Task = env['project.task'].with_context(active_test=False)
    mains = Task.search([('sh_is_step', '=', False), ('depend_on_ids', '!=', False),
                         ('is_template', '=', False), ('state', 'not in', ('1_done', '1_canceled'))])
    mains._sh_step_sync(source='backfill')
