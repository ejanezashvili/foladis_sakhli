"""The department of a task follows its main responsible (D-18).

A job often runs through several departments: the main task belongs to one, a step of its sequence
to another. A task must stand on the board of the department that does it.

- "თანმიმდევრობა", adding / editing a step: choosing the responsible fills the field "დეპარტამენტი"
  with his department (static/src/task_chain); it can still be changed by hand, and a department
  chosen by hand is kept.
- The main responsible is changed later (any task, any path - models/task_handover.py): the task
  moves to the department of the new responsible, unless he already belongs to the task's department
  (works in it or in a department below it, or heads it).
- "His department" is the department of his employee card; if it has no board, the nearest
  department above it that has one. No employee card / no board found - the task stays where it is.
- The number of the task (`sh_number`) is never changed by a move.
- A step that stands in another department than its main task (`sh_step_foreign`) is shown as a card
  of its own on boards and lists - otherwise the people of its department, who do not see the main
  task's board, could not find it (a filter by department found nothing). Steps of the same
  department stay inside the card of their main task (models/task_card_lists.py).
"""
from odoo import api, fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    # the main task of the sequence the task is a step of (the task itself when it is not a step);
    # the same walk as _sh_chain_main, stored to be searchable
    sh_main_task_id = fields.Many2one('project.task', string='მთავარი დავალება (თანმიმდევრობა)',
                                      compute='_compute_sh_main_task_id', store=True, recursive=True, index=True)
    sh_step_foreign = fields.Boolean('ნაბიჯი სხვა დეპარტამენტში', compute='_compute_sh_step_foreign',
                                     store=True, index=True)

    @api.depends('dependent_ids', 'dependent_ids.sh_main_task_id')
    def _compute_sh_main_task_id(self):
        for task in self:
            nxt = task.dependent_ids.sorted('id')[:1]
            task.sh_main_task_id = (nxt.sh_main_task_id or nxt) if nxt else task._origin

    @api.depends('sh_is_step', 'project_id', 'sh_main_task_id.project_id')
    def _compute_sh_step_foreign(self):
        for task in self:
            main = task.sh_main_task_id
            task.sh_step_foreign = bool(task.sh_is_step and main and task.project_id
                                        and main.project_id and main.project_id != task.project_id)

    @api.model
    def _sh_home_project(self, user):
        """The department board of the user's own department (or of the nearest one above it)."""
        Project = self.env['project.project'].sudo()
        employee = self.env['hr.employee'].sudo().search([('user_id', '=', user.id)], limit=1)
        department = employee.department_id
        while department:
            board = Project.search([('sh_department_id', '=', department.id), ('sh_is_department', '=', True),
                                    ('is_template', '=', False)], limit=1)
            if board:
                return board
            department = department.parent_id
        return Project

    @api.model
    def _sh_user_in_department(self, user, department):
        """He works in the department or below it, or heads it - the same people
        `sh_chain_users` lists first."""
        if user in department.sudo().sh_all_manager_user_ids:
            return True
        return bool(self.env['hr.employee'].sudo().search_count(
            [('user_id', '=', user.id), ('department_id', 'child_of', department.id)], limit=1))

    def _sh_follow_responsible(self):
        """Move the tasks to the department of their main responsible; returns the moved ones."""
        moved = self.browse()
        for task in self.sudo():
            user, board = task.sh_responsible_id, task.project_id
            if not user or task.is_template or not board.sh_is_department or not board.sh_department_id:
                continue
            if self._sh_user_in_department(user, board.sh_department_id):
                continue
            home = self._sh_home_project(user)
            if not home or home == board:
                continue
            task.with_context(sh_flow_internal=True, sh_dept_chosen=True).write({
                'project_id': home.id,
                'sh_department_project_ids': [(3, board.id), (4, home.id)],
            })
            moved |= task
        return moved

    def write(self, vals):
        follow = ('sh_responsible_id' in vals and vals['sh_responsible_id'] and 'project_id' not in vals
                  and not self.env.context.get('sh_dept_chosen'))
        before = {t.id: t.sh_responsible_id for t in self.sudo()} if follow else {}
        res = super().write(vals)
        if follow:
            # a change only: the first responsible is set together with a chosen department
            self.sudo().filtered(lambda t: before.get(t.id) and before[t.id] != t.sh_responsible_id)._sh_follow_responsible()
        return res

    @api.model
    def sh_chain_users(self, project_id):
        """+ the board of every user's own department: the step form fills "დეპარტამენტი" with it."""
        res = super().sh_chain_users(project_id)
        rows = res['department'] + res['others']
        home = self._sh_home_project_ids([row['id'] for row in rows])
        for row in rows:
            row['project_id'] = home.get(row['id'], False)
        return res

    @api.model
    def _sh_home_project_ids(self, user_ids):
        """{user id: id of his home board} for many users at once - the same answer as
        `_sh_home_project`, in a handful of queries (the step form asks for every user:
        one by one it took about a second)."""
        boards = {}
        for board in self.env['project.project'].sudo().search(
                [('sh_department_id', '!=', False), ('sh_is_department', '=', True), ('is_template', '=', False)]):
            boards.setdefault(board.sh_department_id.id, board.id)
        res = {}
        for employee in self.env['hr.employee'].sudo().search([('user_id', 'in', user_ids)]):
            if employee.user_id.id in res:
                continue
            department = employee.department_id
            while department and department.id not in boards:
                department = department.parent_id
            res[employee.user_id.id] = boards.get(department.id, False) if department else False
        return res
