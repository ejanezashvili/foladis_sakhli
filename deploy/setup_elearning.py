"""eLearning as the company's knowledge base (D-29) - run in the Odoo shell, any number of times:

    sudo -u odoo /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < setup_elearning.py

- the website's homepage is /odoo: employees opening the address still land on the login / the backend;
- the login page keeps Odoo's own look: the view `website.login_layout` (website header / footer around the login,
  Odoo's demo texts „Your Logo“, a fake phone, „Contact Us“) is switched off - run again after an upgrade of `website`;
- the app „ვებსაიტი“ (site builder, not used) is shown in developer mode only;
- HR gets the eLearning officer group: HR and the administrator add courses and content. HR here = the time off
  officers (hr_holidays.group_hr_holidays_user) - every employee has hr.group_hr_user / hr_manager on this database,
  so that group must not be used (2026-12-07: the first run did, every user became an officer - undone below);
- menu „სასწავლო კურსები“ (/slides) for every employee;
- courses with the user manuals as PDF, read from /tmp/sh_elearning/<file>.pdf (missing files are skipped):
  „ახალი თანამშრომლისთვის“ - every signed-in employee; „HR-ისთვის“ - HR only (members, on invitation).
"""
import base64
import os

DIR = '/tmp/sh_elearning'

# --- website: no public home page, the address leads to the system
website = env['website'].search([], limit=1)
website.write({'homepage_url': '/odoo', 'name': 'ფოლადის სახლი'})
print('website', website.id, website.homepage_url)
login_layout = env.ref('website.login_layout', raise_if_not_found=False)
if login_layout and login_layout.active:
    login_layout.active = False
print('website login layout active:', bool(login_layout and login_layout.active))

# the „ვებსაიტი“ app (site builder) is not used - only in developer mode, like deploy/hide_unused_menus.py
site_menu = env.ref('website.menu_website_configuration', raise_if_not_found=False)
menu_groups = 'group_ids' if 'group_ids' in env['ir.ui.menu']._fields else 'groups_id'
if site_menu:
    site_menu.write({menu_groups: [(6, 0, [env.ref('base.group_no_one').id])]})
    print('website app menu: developer mode only')

# --- HR adds content
officer = env.ref('website_slides.group_website_slides_officer')
hr = env.ref('hr_holidays.group_hr_holidays_user')
wrong = env.ref('hr.group_hr_user')
if officer in wrong.implied_ids:  # first run of 2026-12-07
    wrong.write({'implied_ids': [(3, officer.id)]})
if officer not in hr.implied_ids:
    hr.write({'implied_ids': [(4, officer.id)]})
users_field = 'user_ids' if 'user_ids' in env['res.groups']._fields else 'users'
internal = env['res.users'].search([('share', '=', False)])
hr_users = internal.filtered(lambda u: u.has_group('hr_holidays.group_hr_holidays_user') or u.has_group('base.group_system'))
not_hr = officer[users_field] - hr_users
if not_hr:
    officer.write({users_field: [(3, u.id) for u in not_hr]})
missing = hr_users - officer[users_field]
if missing:
    officer.write({users_field: [(4, u.id) for u in missing]})
env.invalidate_all()
print('HR users', ', '.join(hr_users.mapped('name')), '- officers now',
      len(internal.filtered(lambda u: u.has_group('website_slides.group_website_slides_officer'))))

# --- menu for every employee
Menu = env['ir.ui.menu']
groups_field = 'group_ids' if 'group_ids' in Menu._fields else 'groups_id'
act = env['ir.actions.act_url'].search([('url', '=', '/slides')], limit=1) or env['ir.actions.act_url'].create(
    {'name': 'სასწავლო კურსები', 'url': '/slides', 'target': 'self'})
ref = 'ir.actions.act_url,%d' % act.id
menu = Menu.search([('action', '=', ref)], limit=1)
vals = {'name': 'სასწავლო კურსები', 'action': ref, 'sequence': 95,
        'web_icon': 'website_slides,static/description/icon.png',
        groups_field: [(6, 0, [env.ref('base.group_user').id])]}
if menu:
    menu.write(vals)
else:
    menu = Menu.create(vals)
print('menu', menu.id)

# --- courses
Channel, Slide = env['slide.channel'], env['slide.slide']
admin = env.ref('base.user_admin')


def course(name, short, visibility, enroll, ctype, docs, members=None):
    channel = Channel.search([('name', '=', name)], limit=1)
    if not channel:
        channel = Channel.create({
            'name': name, 'description_short': short, 'description': short, 'visibility': visibility,
            'enroll': enroll, 'channel_type': ctype, 'user_id': admin.id, 'is_published': True})
    for seq, (title, fname) in enumerate(docs, 1):
        path = os.path.join(DIR, fname)
        if Slide.search_count([('channel_id', '=', channel.id), ('name', '=', title)]) or not os.path.exists(path):
            continue
        with open(path, 'rb') as f:
            data = base64.b64encode(f.read())
        Slide.create({'name': title, 'channel_id': channel.id, 'slide_category': 'document',
                      'source_type': 'local_file', 'binary_content': data, 'is_published': True,
                      'sequence': seq})
        print('  +', title)
    if members:
        extra = channel.sudo().channel_partner_ids.filtered(lambda m: m.partner_id not in members.partner_id)
        extra.unlink()
        channel._action_add_members(members.partner_id)
    print('course', channel.id, name, len(channel.slide_ids), 'materials')
    return channel


course('ახალი თანამშრომლისთვის',
       '<p>სისტემის სახელმძღვანელოები: დავალებები, შვებულება, Odoo კომპიუტერზე და ტელეფონზე.</p>',
       'connected', 'public', 'training', [
           ('დავალებების მართვა', 'tasks.pdf'),
           ('შვებულება', 'timeoff.pdf'),
           ('Odoo პროგრამა კომპიუტერზე', 'desktop.pdf'),
           ('Odoo ტელეფონზე', 'phone.pdf'),
       ])
course('HR-ისთვის',
       '<p>HR-ის სახელმძღვანელოები: კადრების პროცესები და თანამშრომლების ბარათები.</p>',
       'members', 'invite', 'documentation', [
           ('კადრები', 'hr_processes.pdf'),
           ('თანამშრომლები', 'employees.pdf'),
       ], members=hr_users)

env.cr.commit()
print('done')
