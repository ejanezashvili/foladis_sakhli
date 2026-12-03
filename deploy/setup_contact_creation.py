"""Every employee may create a customer („კლიენტი“) - standard right "Contact Creation".

The task's „კლიენტი“ field is a contact (res.partner). Creating one needs base.group_partner_manager;
on 2026-12-03 none of the internal users had it, so the field offered no "Create". The standard
setting is used, no code: the internal-user group implies "Contact Creation", so every current and
future internal user gets it.

Usage (Odoo shell, safe to re-run):
  sudo -u odoo /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < setup_contact_creation.py
"""
user_group = env.ref('base.group_user')
creation = env.ref('base.group_partner_manager')
if creation not in user_group.implied_ids:
    user_group.write({'implied_ids': [(4, creation.id)]})
env.cr.commit()

internal = env['res.users'].search([('share', '=', False)])
print('internal users:', len(internal),
      '| with Contact Creation:', len(internal.filtered(lambda u: u.has_group('base.group_partner_manager'))))
