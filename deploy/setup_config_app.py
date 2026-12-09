"""App „კონფიგურაცია“: the „კონფიგურაცია“ / „პარამეტრები“ menus of every app are gathered under one app that only
the group „კონფიგურაცია (მხოლოდ ადმინისტრატორი)“ sees - its only member is the main administrator (D-40).
Configuration only (menus and one group), no module: the menus are moved (parent) and named after their app.
What a person may open by a direct link does not change - only the menus.

Run in the Odoo shell:  sudo -u odoo /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d steelhouse --no-http < setup_config_app.py
MODE: 'rehearse' prints and rolls back; 'save' keeps; 'undo' puts every menu back and removes the app and the group.
Re-run with 'save' after an upgrade (-u) of project / hr / hr_holidays / website_slides / steelhouse_hr_tasks ... :
an upgrade puts the menus of that module back to their app.
"""
import ast

MODE = 'rehearse'
MOD = '__steelhouse__'          # owner of the xml ids made by this script
KEY = 'steelhouse.config_app'   # original parent / sequence / names, kept for 'undo'
# (menu, name inside the new app)
MOVES = [
    ('project.menu_project_config', 'დავალებები'),
    ('hr.menu_human_resources_configuration', 'თანამშრომლები'),
    ('hr_holidays.menu_hr_holidays_configuration', 'შვებულება'),
    ('steelhouse_hr_tasks.menu_sh_hr_config', 'კადრები'),
    ('website_slides.website_slides_menu_configuration', 'კურსები'),
    ('mail.menu_configuration', 'დისკუსია'),
    ('calendar.calendar_menu_config', 'კალენდარი'),
    ('contacts.res_partner_menu_config', 'კონტაქტები'),
    ('website.menu_website_global_configuration', 'ვებსაიტი'),
    ('mass_mailing.mass_mailing_configuration', 'ელფოსტით მარკეტინგი'),
]
LANGS = [code for code, _name in env['res.lang'].get_installed()]
Menu = env['ir.ui.menu'].with_context(active_test=False)
Param = env['ir.config_parameter'].sudo()
saved = ast.literal_eval(Param.get_param(KEY) or '{}')


def xref(name, model, vals):
    rec = env.ref('%s.%s' % (MOD, name), raise_if_not_found=False)
    if rec:
        rec.write(vals)
        return rec
    rec = env[model].create(vals)
    env['ir.model.data'].create({'module': MOD, 'name': name, 'model': model, 'res_id': rec.id, 'noupdate': True})
    return rec


def set_name(menu, name):
    for lang in LANGS:
        menu.with_context(lang=lang).name = name


if MODE == 'undo':
    for xmlid, old in saved.items():
        menu = env.ref(xmlid, raise_if_not_found=False)
        if not menu:
            continue
        parent = env.ref(old['parent'], raise_if_not_found=False) if old['parent'] else Menu
        menu.write({'parent_id': parent.id if parent else False, 'sequence': old['sequence']})
        for lang, name in old['names'].items():
            menu.with_context(lang=lang).name = name
        print('back', xmlid)
    for name in ('menu_sh_config_root', 'group_sh_config_app'):
        rec = env.ref('%s.%s' % (MOD, name), raise_if_not_found=False)
        if rec:
            rec.unlink()
    Param.set_param(KEY, '{}')
else:
    admin = env.ref('base.user_admin')
    users_field = 'user_ids' if 'user_ids' in env['res.groups']._fields else 'users'
    group = xref('group_sh_config_app', 'res.groups', {
        'name': 'კონფიგურაცია (მხოლოდ ადმინისტრატორი)', users_field: [(6, 0, [admin.id])]})
    root = xref('menu_sh_config_root', 'ir.ui.menu', {
        'name': 'კონფიგურაცია', 'parent_id': False, 'sequence': 900,
        'web_icon': 'base,static/description/settings.png', 'group_ids': [(6, 0, [group.id])]})
    set_name(root, 'კონფიგურაცია')
    for seq, (xmlid, name) in enumerate(MOVES, 1):
        menu = env.ref(xmlid, raise_if_not_found=False)
        if not menu:
            print('not found', xmlid)
            continue
        if xmlid not in saved:      # the first run remembers where the menu was
            parent_xmlid = menu.parent_id.get_external_id().get(menu.parent_id.id) if menu.parent_id else False
            saved[xmlid] = {'parent': parent_xmlid, 'sequence': menu.sequence,
                            'names': {lang: menu.with_context(lang=lang).name for lang in LANGS}}
        menu.write({'parent_id': root.id, 'sequence': seq * 10})
        set_name(menu, name)
        print('moved', xmlid, '->', name, '| groups', menu.group_ids.mapped('name'), '| children', len(menu.child_id))
    Param.set_param(KEY, repr(saved))
    env.flush_all()
    # who sees the app, and that the others lost the old menus
    env.registry.clear_cache()
    moved_ids = [env.ref(x).id for x, _n in MOVES if env.ref(x, raise_if_not_found=False)]
    seen_by = []
    for user in env['res.users'].search([('share', '=', False)]):
        # the menus the web client really gets (a menu under a hidden app is not loaded)
        loaded = {int(k) for k in Menu.with_user(user).with_context(lang=user.lang).load_menus(False) if str(k).isdigit()}
        if root.id in loaded or loaded & set(moved_ids):
            seen_by.append(user.login)
    print('app or its menus visible to:', seen_by)
    print('group members:', group[users_field].mapped('login'))

if MODE == 'rehearse':
    env.cr.rollback()
    print('ROLLED BACK (rehearse)')
else:
    env.cr.commit()
    print('SAVED' if MODE == 'save' else 'UNDONE')
