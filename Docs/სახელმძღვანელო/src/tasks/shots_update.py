"""Read-only screenshots for the task manual (no click changes data). Env SH_LOGIN, SH_PASSWORD. Run: py shots_update.py [name ...]"""
import os, sys
from playwright.sync_api import sync_playwright
B = 'http://146.255.249.126'
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots')
ONLY = set(sys.argv[1:])

def wait(pg, ms=2500):
    pg.wait_for_load_state('load'); pg.wait_for_timeout(ms)

def open_app(pg):
    pg.goto(B + '/odoo', timeout=90000); wait(pg)
    pg.get_by_text('დავალებების მართვა', exact=True).first.click(); wait(pg, 3500)

def menu(pg, top, item=None):
    pg.locator('.o_main_navbar .o_menu_sections').get_by_text(top, exact=True).first.click(); pg.wait_for_timeout(900)
    if item:
        pg.locator('.dropdown-menu .dropdown-item, .o-dropdown--menu .dropdown-item').filter(has_text=item).first.click()
    wait(pg, 3500)

def shot(pg, name, clip=None):
    pg.screenshot(path=f'{O}/{name}.png', clip=clip)

JOBS = {}
def job(f): JOBS[f.__name__] = f; return f

@job
def s01_home(pg): pg.goto(B + '/odoo', timeout=90000); wait(pg); shot(pg, 's01_home')
@job
def s02_departments(pg): open_app(pg); shot(pg, 's02_departments')
@job
def s03_dashboard(pg):
    open_app(pg); menu(pg, 'მთავარი'); shot(pg, 's03_dashboard')
    pg.mouse.wheel(0, 700); pg.wait_for_timeout(1500); shot(pg, 's03b_dashboard_lower')
@job
def s04_my_tasks(pg):
    open_app(pg); menu(pg, 'დავალებები', 'ჩემი დავალებები'); shot(pg, 's04_my_tasks')
@job
def s15_recurring(pg): open_app(pg); menu(pg, '⟳ განმეორებადი'); shot(pg, 's15_recurring')
@job
def n_hold_board(pg):
    """the board of a held [ტრენინგი] task: column „შეჩერებული“, the yellow band, the form with „განახლება“"""
    pg.goto(B + '/odoo/project/18/tasks', timeout=90000); wait(pg, 4500)
    shot(pg, 'n_hold_board')
    held = pg.locator('.o_kanban_record:has(.fa-pause)').first
    held.screenshot(path=f'{O}/n_hold_card.png')
    pg.goto(B + '/odoo/project.task/3951', timeout=90000); wait(pg, 4000); shot(pg, 'n_hold_form')
@job
def n_report_menu(pg):
    pg.goto(B + '/odoo', timeout=90000); wait(pg)
    pg.get_by_text('რეპორტინგი', exact=True).first.click(); wait(pg, 4000); shot(pg, 'n_timeline')
    pg.locator('.o_main_navbar .o_menu_sections').get_by_text('სხვა', exact=True).first.click(); pg.wait_for_timeout(900)
    shot(pg, 'n_report_menu', clip={'x': 0, 'y': 0, 'width': 1440, 'height': 260}); pg.keyboard.press('Escape')
    kpi = pg.locator('.o_sh_tl_kpi:not([disabled])').first
    kpi.click(); pg.wait_for_timeout(2500)
    pg.locator('.o_sh_tl_kpilist').scroll_into_view_if_needed(); pg.wait_for_timeout(800); shot(pg, 'n_timeline_list')

with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge')
    pg = br.new_page(viewport={'width': 1440, 'height': 860})
    pg.goto(B + '/web/login', timeout=90000)
    pg.fill('input[name=login]', os.environ['SH_LOGIN']); pg.fill('input[name=password]', os.environ['SH_PASSWORD'])
    pg.click('button[type=submit]'); wait(pg, 3000)
    for n, f in JOBS.items():
        if ONLY and n not in ONLY: continue
        try: f(pg); print('OK', n)
        except Exception as e:
            print('FAIL', n, str(e).split('\n')[0][:200]); pg.screenshot(path=f'{O}/{n}__fail.png')
    br.close()
