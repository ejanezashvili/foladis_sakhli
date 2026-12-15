"""„თანამშრომლები → დეპარტამენტები“ shows every department to every employee (owner 2026-12-15, D-47).

Odoo 19 filters that page by `has_read_access`: a user without HR rights sees only the departments he manages (and
their sub-departments), so since HR rights were kept for HR only (2026-12-09) a head saw only his own unit and an
employee who heads nothing saw an empty page. The page is for looking at the structure only - every internal user
already reads every department (standard access row) - so the filter is opened for internal users. Editing
departments still needs HR rights; the company rule on departments still applies; task boards (D-43) are not touched.
"""
from odoo import models


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    def _search_has_read_access(self, operator, value):
        if operator == 'in' and self.env.user._is_internal():
            return [(1, '=', 1)]
        return super()._search_has_read_access(operator, value)
