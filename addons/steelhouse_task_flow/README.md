<!-- last-synced: 2026-12-03, commit: 5265772 -->
# steelhouse_task_flow

Task management for ფოლადის სახლი on Odoo 19.0 Community: stages with a fixed meaning, review by the author, sequences of steps across departments, hold / resume, visibility by a list, boards, home page, approvals app, reports.
Version in git 19.0.1.196.0 (2026-12-02; 196: 'შემმოწმებლები' on the task form is chosen by the creator - left empty, the creator - and on a saved task by those who may edit it; only admins before, D-24; 195: every user reads every department board, so 'დეპარტამენტი' of a new task lists all departments; the tasks on a board stay limited, `rule_sh_project_department`, D-23; 195-196 not checked on the server yet). Installed on the live server: 19.0.1.194.0 (deployed 2026-12-02; 194: the repeat start field is labelled 'დაწყება' (was 'ციკლის დაწყება'; 'განმეორების დაწყება' in the change log); the chat progress message ends with the request line 'გთხოვთ, დარჩენილი დავალებები დროულად შეასრულოთ.'; 193: OdooBot's progress message in the shared chat is short and plain - the count, what was finished, the parts that can be worked on now (up to three) and how many are left; no icons, no bar, no full list - `models/task_chat_progress.py`; 192: the same line on the card is red, 'დასარედაქტირებელი: N. name', when the reviewer sent the viewer's step back (stage kind `returned`) - it comes before the other states; the other two say 'შესასრულებელი' (was 'შენი ჯერია') and 'მოლოდინში' (was 'შენი ნაბიჯი ელოდება'); 191: the card of a main task tells the viewer about his own step without opening the list - 'შენი ჯერია: N. name' (green) or 'შენი ნაბიჯი ელოდება: N. name' - `sh_my_step_state` / `sh_my_step_text` in `models/task_card_lists.py`, on every board and list of cards; 190: the app is called 'დავალებების მართვა' (was 'პროექტი') - `project.menu_main_pm` in `_sh_set_ka_names`; the step form gets the home board of every user in one pass, `_sh_home_project_ids` in `models/task_department.py` - 6 queries instead of about 380, 0.03 s instead of 0.9 s; 189, deployed 2026-12-01: the page of all tasks is called 'მთავარი დავალებები' (was 'პროექტები') and shows main tasks only - no step cards, `views/all_tasks_views.xml`; in the 'თანმიმდევრობა' tab the user's own steps are bold in dark lilac with the tag 'შენი დავალება' and the tab opens scrolled to them - `mine` in `sh_chain_data`, `static/src/task_chain`; the step card says 'ეტაპი' instead of 'სტადია'; D-20; 188: a waiting step's card names only the steps it waits for directly and counts the earlier open ones in one line - `sh_step_info`, `models/task_card_lists.py`; the button '🙋 დაწყების მოთხოვნა' is on the form only, the card keeps the note that the start was asked for - `views/task_start_request_views.xml`; two-digit step numbers in the card list stay on one line; 187, deployed together with 186: the lists on a task card - 'თანმიმდევრობა', 'ქვედავალებები' - show every item, no 'more' link, `static/src/card_lists`; the 'button' shortcut of the text editor is hidden, `static/src/task_form/task_form_design.scss`, D-19; 186: a sequence step that stands in another department than its main task is a card of its own - `sh_step_foreign`, D-18). (184-185: the department of a task follows its main responsible - the step form fills it in, a change of the responsible moves the task, `models/task_department.py`, D-18; 183-184: changing the main responsible or the assignees on the form opens a dialog that asks for the reason - widget `sh_responsible` and `FormController.onWillSaveRecord`, `static/src/task_handover`; the reason and the kind of change are kept in the change log; 181-182: 'ყველა დავალება' opens the 'პროექტები' page and shows the steps the user is main responsible of; the main responsible is changed in the field by the responsible / an assignee / a reviewer / an admin, logged in `steelhouse.task.responsible.change` with the report 'პასუხისმგებლის ცვლილებები' - `models/task_handover.py`, D-17; the 'თანმიმდევრობა' tab comes first).
`steelhouse_hr_tasks` builds on this module (stage kinds, `_sh_stage_of_kind`, `sh_extra_viewer_ids`, reason windows) - tell before changing them.

## Dependencies
`project`, `hr`, `steelhouse_hr`.

## Install / upgrade
1. Back up the database (`pg_dump -Fc steelhouse`), keep a copy of the current module folder.
2. Copy the module to `/opt/odoo/custom-addons/steelhouse_task_flow` (owner `odoo`).
3. `systemctl stop odoo`, then `odoo --config /etc/odoo/odoo.conf -d steelhouse -u steelhouse_task_flow --stop-after-init --no-http --logfile=<log>`.
4. The log must have no `ERROR` / `CRITICAL` line; otherwise put the old folder back.
5. `systemctl start odoo`; after a front-end change check the JS bundle with `node --check`.

## Configuration
- Stage meaning: Project → Configuration → Stages, field `sh_kind` on every stage.
- Who sees whose tasks: Project → Configuration → „დავალებების ხილვა“ (system administrators only). Initial list: `deploy/setup_task_visibility.py`.
- Groups: none of its own. Project administrators (`project.group_project_manager`) see and change everything.
- Scheduled jobs: `ir_cron_sh_repeat` (hourly), `ir_cron_sh_overdue_notify` (hourly), `ir_cron_sh_weekly_digest` (daily), `ir_cron_sh_place_personal` (daily).
- Department boards: a `project.project` with `sh_is_department` and `sh_department_id`.

## Known limitations
- No automated tests; checked by hand on the live server.
- Notifications go to Discuss only (no SMTP on the server).
- The next step can be allowed to start only when the previous one is on hold; "დაწყების მოთხოვნა" only notifies.
- The sequence diagram shows at most 80 tasks.
- A task's performer can edit the whole sequence of his task (the tab is read-only only without write access).
- UI strings are Georgian in the source; there is no translation file.

## Docs
`../../README.md` (change log), `../../Docs/SPEC.md`, `../../Docs/ARCHITECTURE.md`, `../../Docs/DECISIONS.md`, video manuals in `../../Docs/ვიდეო მანუალები/`.
