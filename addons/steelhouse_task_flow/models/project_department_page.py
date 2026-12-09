"""The page „დეპარტამენტები“ lists only the employee's own departments (D-43).

Every internal user may read every department board (D-23), so that a task can be created for any department
- the field „დეპარტამენტი“ on the task keeps offering all of them. The page itself shows an employee only the
boards of the departments set for him on „დავალებების ხილვა → დეპარტამენტები“ (sub-departments included, D-42).
A board with no HR department (e.g. „კადრები“) is listed when he sees one of its tasks. Project administrators
and „ყველა დავალებას ხედავს“ see every board, as before.

The page is known by the context key `sh_dept_page` of its actions or - when a browser still holds the action
from before - by its domain: a department board, not a template, and no `active` / `company_id` / `id` leaf
(the task's field and its "search more" always have them).
"""
from odoo import api, models


class ProjectProject(models.Model):
    _inherit = 'project.project'

    def _sh_is_dept_page(self, domain):
        if self.env.context.get('sh_dept_page'):
            return True
        leaves = [tuple(leaf) for leaf in (domain or []) if isinstance(leaf, (list, tuple)) and len(leaf) == 3]
        used = {leaf[0] for leaf in leaves}
        return ('sh_is_department', '=', True) in leaves and ('is_template', '=', False) in leaves \
            and not used & {'active', 'company_id', 'id'}

    def _sh_dept_page_domain(self, domain):
        user = self.env.user
        if self.env.su or not self._sh_is_dept_page(domain) or user.sh_see_all_tasks \
                or user.has_group('project.group_project_manager'):
            return domain
        own = user.sh_see_department_all_ids.ids
        loose = self.sudo().search([('sh_is_department', '=', True), ('sh_department_id', '=', False)])
        seen = self.env['project.task']._read_group([('project_id', 'in', loose.ids)], ['project_id'])
        loose_ids = [project.id for (project,) in seen]
        return list(domain or []) + ['|', ('sh_department_id', 'in', own), ('id', 'in', loose_ids)]

    @api.model
    def web_search_read(self, domain, specification, offset=0, limit=None, order=None, count_limit=None):
        return super().web_search_read(self._sh_dept_page_domain(domain), specification, offset=offset,
                                       limit=limit, order=order, count_limit=count_limit)

    @api.model
    def web_read_group(self, domain, groupby, aggregates=(), limit=None, offset=0, order=None, **kwargs):
        return super().web_read_group(self._sh_dept_page_domain(domain), groupby, aggregates=aggregates,
                                      limit=limit, offset=offset, order=order, **kwargs)
