"""„ახალი თანამშრომლებიც ავტომატურად“ (D-33): a course switch over the standard „Auto Enroll Groups“ - on means the
group of internal users is in enroll_group_ids, so every employee (also one created later) becomes a member."""
from odoo import api, fields, models


class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    sh_enroll_all_employees = fields.Boolean(
        'ყველა თანამშრომელი ავტომატურად', compute='_compute_sh_enroll_all_employees',
        inverse='_inverse_sh_enroll_all_employees',
        help='ყველა თანამშრომელი, მათ შორის ახლად დამატებული, ავტომატურად ხდება კურსის მონაწილე.')

    @api.depends('enroll_group_ids')
    def _compute_sh_enroll_all_employees(self):
        group = self.env.ref('base.group_user')
        for channel in self:
            channel.sh_enroll_all_employees = group in channel.enroll_group_ids

    def _inverse_sh_enroll_all_employees(self):
        group = self.env.ref('base.group_user')
        for channel in self:
            if channel.sh_enroll_all_employees and group not in channel.enroll_group_ids:
                channel.enroll_group_ids = [(4, group.id)]
            elif not channel.sh_enroll_all_employees and group in channel.enroll_group_ids:
                channel.enroll_group_ids = [(3, group.id)]
