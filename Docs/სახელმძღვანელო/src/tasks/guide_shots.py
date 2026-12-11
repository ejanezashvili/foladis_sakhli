"""Screenshots for the task-app guide (login from SH_LOGIN / SH_PASSWORD), on the [ნიმუში] sample tasks."""
import os
import sys
from playwright.sync_api import sync_playwright

B = 'http://146.255.249.126'
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gshots')
os.makedirs(O, exist_ok=True)
T1, T2, T3, MAIN = (int(x) for x in sys.argv[1:5])
ONLY = set(sys.argv[5:])


def run(pg, name, fn):
    if ONLY and name not in ONLY:
        return
    try:
        fn()
        print('OK', name)
    except Exception as e:  # keep going, report
        print('FAIL', name, str(e).split('\n')[0][:160])
        pg.screenshot(path=f'{O}/{name}__fail.png')


def wait(pg, ms=2500):
    pg.wait_for_load_state('load')
    pg.wait_for_timeout(ms)


def shot(pg, name, clip=None):
    pg.screenshot(path=f'{O}/{name}.png', clip=clip)


def open_app(pg):
    pg.goto(B + '/odoo')
    wait(pg, 2500)
    pg.get_by_text('დავალებების მართვა', exact=True).first.click()
    wait(pg, 3500)


def menu(pg, top, item=None):
    pg.locator('.o_main_navbar .o_menu_sections').get_by_text(top, exact=True).first.click()
    pg.wait_for_timeout(900)
    if item:
        pg.locator('.dropdown-menu .dropdown-item, .o-dropdown--menu .dropdown-item').filter(has_text=item).first.click()
    wait(pg, 3500)


def form(pg, task_id):
    pg.goto(f'{B}/odoo/project.task/{task_id}')
    wait(pg, 4000)


with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge')
    pg = br.new_page(viewport={'width': 1440, 'height': 860})
    pg.goto(B + '/web/login')
    pg.fill('input[name=login]', os.environ['SH_LOGIN'])
    pg.fill('input[name=password]', os.environ['SH_PASSWORD'])
    pg.click('button[type=submit]')
    wait(pg, 3000)

    def s01():
        pg.goto(B + '/odoo'); wait(pg); shot(pg, 's01_home')
    run(pg, 's01_home', s01)

    def s02():
        open_app(pg); shot(pg, 's02_departments')
    run(pg, 's02_departments', s02)

    def s03():
        open_app(pg); menu(pg, 'მთავარი'); wait(pg, 2500); shot(pg, 's03_dashboard')
        pg.mouse.wheel(0, 700); pg.wait_for_timeout(1500); shot(pg, 's03b_dashboard_lower')
    run(pg, 's03_dashboard', s03)

    def s04():
        open_app(pg); menu(pg, 'დავალებები', 'ჩემი დავალებები'); shot(pg, 's04_my_tasks')
    run(pg, 's04_my_tasks', s04)

    def s05():
        open_app(pg); menu(pg, 'დავალებები', 'ჩემი დავალებები')
        pg.locator('.o_searchview_dropdown_toggler, .o_searchview .dropdown-toggle').first.click()
        pg.wait_for_timeout(1500); shot(pg, 's05_filters')
        pg.keyboard.press('Escape')
        pg.fill('.o_searchview_input', 'ნიმუში'); pg.wait_for_timeout(1200); shot(pg, 's05b_search_typed')
        pg.keyboard.press('Enter'); wait(pg, 2500); shot(pg, 's05c_search_result')
    run(pg, 's05_filters', s05)

    def s06():
        open_app(pg); menu(pg, 'დავალებები', 'ჩემი დავალებები')
        pg.locator('.o_control_panel button.o-kanban-button-new, .o_control_panel .o_list_button_add, '
                   '.o_control_panel button:has-text("ახალი")').first.click()
        pg.wait_for_timeout(2500); shot(pg, 's06_new_task')
    run(pg, 's06_new_task', s06)

    def s07():
        form(pg, T1); shot(pg, 's07_task_form')
        pg.mouse.wheel(0, 650); pg.wait_for_timeout(1200); shot(pg, 's07b_task_form_lower')
    run(pg, 's07_task_form', s07)

    def s08():
        form(pg, T1)
        pg.locator('button:has-text("მიღება")').first.click(); wait(pg, 3000); shot(pg, 's08_accepted')
    run(pg, 's08_accepted', s08)

    def s09():
        form(pg, T1)
        pg.locator('button:has-text("შესრულებულია")').first.click(); pg.wait_for_timeout(2500)
        shot(pg, 's09_done_dialog')
        dlg = pg.locator('.modal .modal-footer button.btn-primary')
        if dlg.count():
            dlg.first.click()
        wait(pg, 3000); shot(pg, 's09b_in_review')
    run(pg, 's09_done', s09)

    def s10():
        form(pg, T3); shot(pg, 's10_overdue_form')
        bar = pg.locator('.o_statusbar_status')
        btn = bar.locator('button', has_text='შეჩერებული')
        if not (btn.count() and btn.first.is_visible()):
            bar.locator('.dropdown-toggle, button:has-text("...")').first.click(); pg.wait_for_timeout(800)
            btn = pg.locator('.dropdown-menu .dropdown-item', has_text='შეჩერებული')
        btn.first.click(); pg.wait_for_timeout(2500); shot(pg, 's10b_hold_dialog')
        pg.keyboard.press('Escape')
    run(pg, 's10_hold', s10)

    def s11():
        pg.goto(B + '/odoo'); wait(pg)
        pg.get_by_text('დადასტურებები', exact=True).first.click(); wait(pg, 4000); shot(pg, 's11_approvals')
        item = pg.get_by_text('კამერების თვიური შემოწმება').first
        item.click(); wait(pg, 3500); shot(pg, 's11b_approval_page')
    run(pg, 's11_approvals', s11)

    def s12():
        form(pg, MAIN)
        pg.locator('.o_notebook .nav-link', has_text='თანმიმდევრობა').first.click(); pg.wait_for_timeout(2500)
        shot(pg, 's12_sequence_top')
        pg.locator('.o_notebook').first.scroll_into_view_if_needed(); pg.wait_for_timeout(800)
        shot(pg, 's12b_sequence')
    run(pg, 's12_sequence', s12)

    def s13():
        open_app(pg); menu(pg, 'დავალებები', 'ჩემი დავალებები')
        pg.fill('.o_searchview_input', 'ნიმუში'); pg.keyboard.press('Enter'); wait(pg, 3000)
        card = pg.locator('.o_kanban_record', has_text='სამუშაო ადგილის მომზადება').first
        card.screenshot(path=f'{O}/s13_step_card.png')
        btn = card.locator('.o_sh_cl_btn').first
        if btn.count():
            btn.click(); pg.wait_for_timeout(1800)
        card.screenshot(path=f'{O}/s13b_step_card_open.png')
        main = pg.locator('.o_kanban_record', has_text='ახალი თანამშრომლის მოწყობა').first
        main.screenshot(path=f'{O}/s13c_main_card.png')
        shot(pg, 's13d_board_sample')
    run(pg, 's13_cards', s13)

    def s14():
        form(pg, T1)
        pg.locator('button:has-text("შიდა შენიშვნა")').first.click(); pg.wait_for_timeout(1500)
        shot(pg, 's14_note')
        chat = pg.locator('button:has-text("საერთო ჩატი")')
        if chat.count():
            chat.first.click(); pg.wait_for_timeout(2500); shot(pg, 's14b_shared_chat')
    run(pg, 's14_chat', s14)

    def s15():
        open_app(pg); menu(pg, '⟳ განმეორებადი'); shot(pg, 's15_recurring')
    run(pg, 's15_recurring', s15)

    def s16():
        pg.goto(B + '/odoo'); wait(pg)
        pg.locator('.o_menu_systray .o-mail-ActivityMenu-counter, .o_menu_systray i.fa-clock-o').first.click()
        pg.wait_for_timeout(1800); shot(pg, 's16_activities')
        pg.keyboard.press('Escape')
        pg.locator('.o_menu_systray .o-mail-MessagingMenu, .o_menu_systray i.fa-comments').first.click()
        pg.wait_for_timeout(1800); shot(pg, 's16b_messages')
    run(pg, 's16_notify', s16)

    br.close()
