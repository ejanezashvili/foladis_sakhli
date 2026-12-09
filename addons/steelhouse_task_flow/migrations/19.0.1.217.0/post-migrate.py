"""Department cards show the task count with the project's „label_tasks“; a board created without it
(„კადრები“) showed the English „Tasks“. Every department board still on the default gets „დავალებები“."""
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    boards = env['project.project'].with_context(active_test=False).search([('sh_is_department', '=', True)])
    for board in boards:
        if (board.label_tasks or 'Tasks').strip() in ('Tasks', 'Task'):
            board.with_context(lang='ka_GE').label_tasks = 'დავალებები'
            board.with_context(lang='en_US').label_tasks = 'დავალებები'
