"""eLearning as the company's knowledge base (D-29) - run in the Odoo shell, any number of times:

    sudo -u odoo /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < setup_elearning.py

- the website's homepage is /odoo: employees opening the address still land on the login / the backend;
- the login page keeps Odoo's own look: the view `website.login_layout` (website header / footer around the login,
  Odoo's demo texts „Your Logo“, a fake phone, „Contact Us“) is switched off - run again after an upgrade of `website`;
- the app „ვებსაიტი“ (site builder, not used) is shown in developer mode only;
- the website speaks Georgian only (no `/en/` in the addresses); Odoo's demo pages (contact us, thank you, task
  submitted) are unpublished; the header / footer of the course pages show the company logo and one line
  „© ფოლადის სახლი“ (no demo phone, e-mail, links, Odoo social links, copyright bar);
- the eLearning management menu is called „კურსების მართვა“ (employees use „სასწავლო კურსები“);
- HR gets the eLearning manager group (edits every course; an officer edits only his own): HR and the administrator add courses and content. HR here = the time off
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

# Georgian only, demo pages off
ka = env['res.lang']._lang_get('ka_GE')
website.write({'default_lang_id': ka.id, 'language_ids': [(6, 0, [ka.id])]})
demo = env['website.page'].search([('url', 'in', ['/contactus', '/contactus-thank-you', '/your-task-has-been-submitted']),
                                   ('is_published', '=', True)])
demo.write({'is_published': False})
print('website languages', website.language_ids.mapped('code'), '- demo pages unpublished', len(demo))

# header / footer of the course pages without Odoo's demo content (what the website editor's options do):
# company logo instead of „Your Logo“; no phone, „Contact us“ button, search; footer = one line, no Odoo links
website.write(dict({f: False for f in website._fields if f.startswith('social_') and f != 'social_default_image'},
                    logo=website.company_id.logo))
for key in ('website.header_call_to_action', 'website.header_text_element', 'website.header_search_box'):
    view = env.ref(key, raise_if_not_found=False)
    if view and view.active:
        view.active = False
footer = env.ref('website.footer_custom')
footer.with_context(website_id=website.id).write({'arch_db': """
<data inherit_id="website.layout" name="Default" active="True">
    <xpath expr="//div[@id='footer']" position="replace">
        <div id="footer" class="oe_structure oe_structure_solo" t-ignore="true" t-if="not no_footer">
            <section class="s_text_block pt16 pb16">
                <div class="container"><p class="text-center text-muted mb-0">© ფოლადის სახლი</p></div>
            </section>
        </div>
    </xpath>
</data>"""})
no_copyright = env.ref('website.footer_no_copyright', raise_if_not_found=False)
if no_copyright and not no_copyright.active:
    no_copyright.active = True
print('header / footer cleaned')
# the header menu „Contact us“ leads to the unpublished /contactus page
contact_menu = env['website.menu'].search([('url', '=', '/contactus'), ('website_id', '=', website.id)])
contact_menu.unlink()
# „Your Account has not yet been verified“ banner on the course pages shows while karma == 0 (website_profile);
# employees are known users - give them the karma the e-mail verification would give
unverified = env['res.users'].search([('share', '=', False), ('karma', '=', 0)])
unverified.write({'karma': 1})
print('contact menu removed', len(contact_menu), '- karma set for', len(unverified), 'users')

# --- HR adds content
officer = env.ref('website_slides.group_website_slides_officer')
hr = env.ref('hr_holidays.group_hr_holidays_user')
wrong = env.ref('hr.group_hr_user')
if officer in wrong.implied_ids:  # first run of 2026-12-07
    wrong.write({'implied_ids': [(3, officer.id)]})
# eLearning „Manager“, not „Officer“: an officer edits only the courses where he is the responsible
# (rule_slide_slide_officer_cw) - HR edits every course (2026-12-07: officer could not edit the admin's course)
manager = env.ref('website_slides.group_website_slides_manager')
if officer in hr.implied_ids:
    hr.write({'implied_ids': [(3, officer.id)]})
if manager not in hr.implied_ids:
    hr.write({'implied_ids': [(4, manager.id)]})
users_field = 'user_ids' if 'user_ids' in env['res.groups']._fields else 'users'
internal = env['res.users'].search([('share', '=', False)])
hr_users = internal.filtered(lambda u: u.has_group('hr_holidays.group_hr_holidays_user') or u.has_group('base.group_system'))
for group in (officer, manager):
    not_hr = group[users_field] - hr_users
    if not_hr:
        group.write({users_field: [(3, u.id) for u in not_hr]})
missing = hr_users - manager[users_field]
if missing:
    manager.write({users_field: [(4, u.id) for u in missing]})
env.invalidate_all()
print('HR users', ', '.join(hr_users.mapped('name')), '- eLearning managers now',
      len(internal.filtered(lambda u: u.has_group('website_slides.group_website_slides_manager'))),
      '- officers', len(internal.filtered(lambda u: u.has_group('website_slides.group_website_slides_officer'))))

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
manage = env.ref('website_slides.website_slides_menu_root')
for lang in ('ka_GE', 'en_US'):
    manage.with_context(lang=lang).name = 'კურსების მართვა'
manage.sequence = 96
print('management menu', manage.with_context(lang='ka_GE').name)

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

# followers = members only: „HR-ისთვის“ had all 97 users as followers (first run of 2026-12-07), so every published
# material notified the whole company
for course in env['slide.channel'].search([]):
    extra = course.message_partner_ids - course.channel_partner_ids.partner_id
    if extra:
        course.message_unsubscribe(partner_ids=extra.ids)
    print('course followers', course.name, len(course.message_partner_ids))
env.cr.commit()
print('done')
