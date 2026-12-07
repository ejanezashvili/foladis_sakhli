"""Course visibility without „Anyone with the link“ (owner 2026-12-07): a course is shown to everyone, to signed-in
employees or to its attendees only - an open link would let anybody outside the company read the materials. The
standard selection is redefined without 'link' (no course uses it)."""
from odoo import fields, models


class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    visibility = fields.Selection([
        ('public', 'Everyone'),
        ('connected', 'Signed In'),
        ('members', 'Course Attendees'),
    ])
