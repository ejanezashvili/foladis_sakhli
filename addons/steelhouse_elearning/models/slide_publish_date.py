"""Publishing at a set time (D-33): a content may get „გამოქვეყნების დრო“; a future time keeps it unpublished and a
cron (every 15 minutes) publishes it when the time has come, then clears the time (so a later manual „unpublish“
is not undone)."""
from odoo import api, fields, models


class SlideSlide(models.Model):
    _inherit = 'slide.slide'

    sh_publish_date = fields.Datetime('გამოქვეყნების დრო', copy=False,
                                      help='ამ დროს მასალა ავტომატურად გამოქვეყნდება.')

    @api.model
    def _sh_future(self, value):
        return bool(value) and fields.Datetime.to_datetime(value) > fields.Datetime.now()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if self._sh_future(vals.get('sh_publish_date')):
                vals['is_published'] = False
        return super().create(vals_list)

    def write(self, vals):
        if self._sh_future(vals.get('sh_publish_date')):
            vals = dict(vals, is_published=False)
        return super().write(vals)

    @api.onchange('sh_publish_date')
    def _onchange_sh_publish_date(self):
        if self._sh_future(self.sh_publish_date):
            self.is_published = False

    @api.model
    def _sh_cron_publish_scheduled(self):
        due = self.sudo().search([('sh_publish_date', '<=', fields.Datetime.now()), ('is_published', '=', False)])
        for slide in due:
            slide.write({'is_published': True, 'sh_publish_date': False})
