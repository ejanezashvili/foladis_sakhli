"""An employee sees his own monthly wage in „ჩემი პროფილი“, nobody else's (D-46).

Odoo keeps the wage on the contract version (`hr.version.wage`, HR administrators only) and the profile has no
wage field. `sh_own_wage` reads it with sudo only for the user himself; for anyone else it stays empty unless the
reader is an HR administrator.
"""
from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    sh_own_wage = fields.Monetary(
        string='თვიური ხელფასი (ბრუტო)', compute='_compute_sh_own_wage', currency_field='sh_own_wage_currency_id')
    sh_own_wage_currency_id = fields.Many2one('res.currency', compute='_compute_sh_own_wage')

    @property
    def SELF_READABLE_FIELDS(self):
        return super().SELF_READABLE_FIELDS + ['sh_own_wage', 'sh_own_wage_currency_id']

    @api.depends_context('uid')
    def _compute_sh_own_wage(self):
        hr_admin = self.env.user.has_group('hr.group_hr_manager')
        for user in self:
            version = user.sudo().employee_id.version_id if (user == self.env.user or hr_admin) else False
            user.sh_own_wage = version.wage if version else 0.0
            user.sh_own_wage_currency_id = version.currency_id if version else self.env.company.currency_id
