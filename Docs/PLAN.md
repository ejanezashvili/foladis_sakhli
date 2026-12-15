<!-- last-synced: 2026-12-15, commit: 836607c -->
# Plan — remaining work

Done work and its history: `Docs/გეგმა.md` (stages, `## Status`) and `README.md` (version by version). This file lists only what is left.
Nothing below starts before the owner approves this file.

## Milestone 0 — Standard-first verification
One step per requirement whose reason for custom code was not recorded. Check the standard feature on the live server, write the result into `Docs/SPEC.md` (Standard-first check) and a `D-<n>` entry in `Docs/DECISIONS.md`.

- [ ] Task visibility: can project privacy + followers + group record rules give "sees only the jobs he takes part in, plus the people / departments on a list"? (now: `security/project_rules.xml`, `models/task_visibility.py`)
- [ ] Start request: would a `mail.activity` on the previous task or an @mention be enough? (now: `models/task_start_request.py`)
- [ ] Repeating tasks: what in standard recurring tasks did not fit? (now: `models/task_repeat.py`)
- [ ] Time off per quarter: what in accrual plans did not fit? (now: `steelhouse_hr/models/leave_balance.py`, `cron_quarter_allocations`)
- [ ] Overdue notifications, weekly digest, monthly mandatory days: standard automated actions / digests checked? (now: `models/task_overdue.py`, `task_notify.py`, `steelhouse_hr/models/mandatory_day_monthly.py`)

## Milestone 1 — Open items (risky / unknown first)
- [x] Deployed `steelhouse_task_flow` 19.0.1.207.0 - 208.0 on 2026-12-08 (207: the step switch shown locked while a previous step is open, „✔ შესრულებულია“ of a main task hidden while a step is open; 208, D-36: a reviewer who marks the task done confirms it) - checked on the server in the Odoo shell with a rollback, not seen in a browser.
- [ ] After the training of group 5 (2026-12-08): delete the ten „[ტრენინგი]“ tasks (two main tasks KVD-PRD-0002 / KVD-PRD-0004 with four steps each) - `deploy/setup_training_g5.py`, `MODE = 'delete'` (the script is not in git: employee names).
- [ ] `models/task_edit_lock.py` has a local, uncommitted change (form fields read-only for people who may not edit, `_get_view`) - not deployed, not reviewed: decide to finish or drop.
- [x] Deployed `steelhouse_task_flow` 19.0.1.205.0 on 2026-12-07 (D-32: a step's sheet without the sequence tab, project, customer, extra viewers, repeat, „დამატებით“, template button) - then open ADM-0054 and a main task in the browser.
- [x] Deploy `steelhouse_task_flow` 19.0.1.201.0 - deployed 2026-12-04, checked on the server (add / block / reassign / delete / undo) (D-27: people of the steps become assignees of the main task; one-time fill of the open main tasks, about 11; undo `deploy/revert_step_assignees.py`) - then check ADM-0132 in the browser (green „⛓“ tags) and the change log.
- [x] Deploy `steelhouse_task_flow` 19.0.1.186.0 (`sh_step_foreign`) - deployed 2026-12-01 together with 187; 187 - 194 deployed 2026-12-01 / 02 (D-19, D-20, D-21) as an overlay of the changed files only.
- [x] Deploy `steelhouse_task_flow` 19.0.1.195.0 - 196.0 (D-23: any department on a new task; D-24: reviewers chosen on the form) - in git (5265772), server not checked; then as a demo user: another department in „დეპარტამენტი“ of a new task, its board empty for him, he cannot edit that board; the creator changes „შემმოწმებლები“. - done: the server has 19.0.1.201.0 (checked 2026-12-06)
- [ ] Look at 186 - 194 in the browser as demo users: a head filtering his department board finds a step of another department; the whole list on a card, two-digit numbers; „მთავარი დავალებები“ without steps; the own step in „თანმიმდევრობა“ (colour, tag, scroll, click opens the task); the line on the main task's card in its three states; the short chat message after a step is confirmed.
- [ ] Asked by the owner on 2026-12-01, not started (needs her answers): in „ჩემი დავალებები“ one card per main task with the person's own steps inside instead of a card per step - which deadline places the card, where „შენი ჯერია“ goes, what happens to the D-18 card of a foreign step.
- [ ] Asked, not decided: a click on a task notification in the bell menu opens the task itself (standard Odoo opens the inbox) - a patch of the `mail` messaging menu, to be tried in a browser first.
- [ ] A task made with the quick create of „ჩემი დავალებები“ has no main responsible (only the performer) - fill it with the creator? Owner to decide.
- [x] 2026-12-04 (owner): every task made by hand while testing, the „[ტრენინგი]“ tasks and the old daily copies of the imported repeating tasks deleted (1 200 tasks, 1 175 chats; backup `steelhouse_20261204_0914_before_cleanup_tests.dump`); kept: the 68 imported main tasks (ADM-0029..0048, BAD-COM-*, SAL-0003..0025, SAL-0351..0381, FIN-ANL-*) with their steps and people, and the 22 templates. Was: test-looking tasks with meaningful names left in the database (HR-0001 - 0006, CALL-0011 / 0018 / 0019, MKT-0001, BRD-MNG-0007 / 0010, FIN-CHA-0016, SAL-0062, ADM-0068, FIN-ANL-0230 / 0231) - owner decides; about 1 080 untouched automatic copies of repeating tasks pile up in „ახალი“ until people start working - clean before the start?
- [x] Counter on the department cards counts steps too - with or without them? Board „კადრები“ has the label „Tasks“ in English. Done 2026-12-09: a card counts what its board shows (main tasks, steps only in another department, 212); „დავალებები“ on every board (217).
- [ ] Questionnaire tasks of accounting (34), logistics (10), finance department (28), customs (8, only 1 complete): waits for the departments' answers (`Docs/კითხვები დეპარტამენტებს.docx`); then a script like `deploy/setup_finance_analytics_tasks.py`, dry run first. „კვირაში რამდენჯერმე“ = twice a week (owner, 2026-11-30).
- [ ] 11 files on the server in `steelhouse_task_flow` that are not in git (`conf_role` / confidential, not loaded by the manifest): find the owner, then add to git or remove.
- [x] Change of the main responsible / assignees with a reason + report (D-17), 19.0.1.181.0 - 184.0 - checked in the browser as demo users (2026-11-29).
- [x] The department of a task follows its main responsible (D-18), 19.0.1.185.0; 74 open steps moved - checked in the browser (2026-11-30).
- [ ] HTTPS on the server (now plain HTTP) - nginx config and steps ready in `deploy/https/` (2026-11-25); waits for a domain from the company.
- [ ] SMTP for outgoing mail; then requirement 4.7 (e-mail notifications) - `Docs/გეგმა.md`.
- [ ] Decide on `addons/steelhouse_project` (not installed): remove from the repo or mark as archived - `addons/steelhouse_project/`, `README.md`.
- [ ] Close or remove the stale `[ ]` items about confidential tasks in `Docs/გეგმა.md` (confidentiality was removed in 19.0.1.176.0) and rewrite row 8.2–8.3 of its requirements map.
- [ ] Remaining `[ ]` items of `Docs/გეგმა.md` ("პროექტების ტესტი" and the points under it) - go through with the owner.

## Milestone 3 — HR processes as tasks („კადრები“) — approved 2026-11-25 („დაიწყე“), module installed (19.0.1.3.0)
Source: the client's three documents (2026-11-25, `Docs/HR/` - not in git): vacancy, hiring, dismissal. Option „დ“
chosen by the owner (2026-11-25); the people are chosen in settings, not fixed in code. D-10.
New module `addons/steelhouse_hr_tasks` (depends on `steelhouse_task_flow`, `hr`); `steelhouse_task_flow` files are
not edited - no version / file clashes with the teammates.
- [x] Settings „კადრები → პარამეტრები“: HR manager(s), director (approves), time keeping (მარიამ პაპაშვილი),
      internal security; legal entities (`steelhouse.legal.entity`: name, organisation code, accountant(s),
      lawyer(s)) - `models/hr_task_config.py`, `views/hr_task_config_views.xml`, access rows.
      Changed while testing (19.0.1.10.0-14.0): per process tabs - required fields and sub-task rules
      (name, chosen people, may be skipped); the legal entity keeps only name + code (owner: „მარტო არჩეული პირი“).
- [x] Board „კადრები“ (one project) - changed while building: the shared columns stay, the process has its own status field `sh_hr_state` (own columns would show in every board's merged views). Original idea: own columns, each tied to an existing stage kind so the
      reports / home page / calendar keep counting right: ახალი (new) → დირექტორთან (review) → დამტკიცებულია
      (in_progress) → გადახდაში (in_progress, vacancy only) → დასრულებულია (done); უარყოფილია / გაუქმებულია
      (cancelled, with the reason window of `task_flow`) - `data/hr_task_board.xml`.
- [x] Task fields by kind (`sh_hr_kind`: ვაკანსია / აყვანა / გათავისუფლება) - vacancy: position, duties,
      requirements, place, schedule, salary; hiring: ID number, phone, address, bank account, e-mail, position,
      salary, schedule, start date, legal entity (+ its code); dismissal: scanned application (attachment),
      real reason, special conditions, last working day, company property handed over - `models/task_hr_process.py`.
- [x] Rule: a task leaves „ახალი“ only with every required field of its kind filled (list of the missing ones).
- [x] Buttons: HR manager „დირექტორს გაგზავნა“; director only „დამტკიცება“ / „უარყოფა“ (reason). On approval:
      hiring / dismissal - the legal entity's accountant + lawyer are added, sub-tasks are made (lawyer:
      documents; time keeping: registration (hiring); accountant: RS.ge; security (dismissal, when ticked)).
- [x] Menu „კადრები“: new vacancy / hiring / dismissal (each opens the form with its kind), the board.
- [x] Visibility: only the people of the job (teammates' `sh_party_user_ids`, 19.0.1.176.0) - check that the
      HR manager, the director, the invited accountant and lawyer see it, other employees do not.
- [x] HR creates fields per process himself (19.0.1.15.0-21.0, D-11): „+ ახალი ველი“ in the required-fields list,
      shown on the request as Odoo properties, deleted from the „ძიება“ window; styled like the other fields.
- [x] Request created via sudo on the board „კადრები“ only - the author's department does not see it (19.0.1.9.0, D-12).
- [ ] Check on the live server with test people, then the owner (in progress with the owner, 2026-11-26).
- [ ] Owner decisions pending: legal entity required on dismissal; move „კადრები“ under the Project menu;
      who besides the participants may see a request (question sent to the company).
- [x] HR creates request templates („ახალი მოთხოვნა → + ახალი შაბლონი“; settings: one tab per template, rename / archive /
      delete on the tab) - 19.0.1.22.0-27.0, D-14.
- [ ] Before launch: delete the test requests (HR-0001…) and test fields (field „ტესტ“ of „აყვანა“, 2026-11-26).

## Milestone 4 — Courses: invitations, scheduled publishing, deadline — approved 2026-12-07 („დავიწყოთ“), installed (19.0.1.0.0)
Source: owner in chat 2026-12-07 (HR runs back and forth between the backend and the website; wants: duration set by HR,
invite one by one / by department / everyone, a publish switch, publishing at a set time, a course deadline with a
reminder). Answers: deadline on the whole course; after the deadline the course stays visible; the reminder goes by
the employee's own Odoo setting (inbox or e-mail); employees are told when HR adds them. D-33.
New module `addons/steelhouse_elearning` (depends on `website_slides`, `hr`); no other module is edited.
- [x] Duration: standard field „Duration“ of a content, HR fills it (no change; `deploy/setup_elearning.py` sets nothing).
- [x] Invitation: the standard window „Add Attendees“ (`slide.channel.invite`) gets „ყველა თანამშრომელი“,
      „დეპარტამენტები“ (with sub-departments) and „თანამშრომლები“; the chosen people are enrolled and get one
      notification „თქვენ დაგემატათ კურსი …“ with a link (`message_notify` - inbox or e-mail by the user's setting).
      Course option „ახალი თანამშრომლებიც ავტომატურად“ = standard „Auto Enroll Groups“ (`enroll_group_ids`).
- [x] Publishing: the column „გამოქვეყნებულია“ in the course's content list becomes a switch (view inherit,
      `boolean_toggle`); a content gets „გამოქვეყნების დრო“ (`sh_publish_date`); a cron every 15 min publishes the
      contents whose time has come (the standard „new content“ message to the course followers stays).
- [x] Deadline: course fields „ბოლო ვადა“ (`sh_deadline`) and „შეხსენება ვადამდე (დღე)“ (`sh_reminder_days`,
      default 3); a daily cron notifies every member who has not finished the course (completion < 100 %); the
      deadline is shown on the course card / page; after the deadline nothing is hidden.
- [x] Checked in the Odoo shell as HR (rolled back): department invite 14 people + inbox notifications, publish time + cron, deadline reminder once, auto-enroll.
- [ ] Owner / HR test in the browser; HR guide (one page) in `Docs/სახელმძღვანელო/`.
- Limits: e-mail reminders go out only after SMTP is set up (Milestone 1); Odoo has one notification setting per
  user (inbox OR e-mail), not both.

## Milestone 5 — Courses: new look from the owner's visuals — approved 2026-12-07 („დაიწყე“)
Source: owner's mockups `ვიზუალი/kursebi_vizualebi_v2/` (46 PNG, English labels - the Georgian translation stays).
Owner's answers: the new look only on courses (other apps keep their colours); course cover = the uploaded image,
a coloured gradient with an icon when there is none. Same screens and fields as today - style only, no new flow.
All in `addons/steelhouse_elearning` (SCSS + small template / view inherits); core and other modules untouched.
- [x] 5.1 Website pages (k01-k10) - installed 19.0.1.18.0, waiting for the owner's look in the browser: header (company logo + name, „მთავარი“, „კურსები“, user menu); „კურსები“ page -
      „ჩემი კურსები“ table + course cards with cover, profile / badges panel on the right; course page - gradient
      band with cover, title, rating, tabs, side card (enrolled, progress, responsible, dates, members, share),
      content list with type icons; lesson page - band with breadcrumb, „კურსის მასალა“ list, viewer, tabs.
- [x] 5.2 Course cover (19.0.1.18.0; the three courses set as in the visuals: violet/users, blue/user, orange/question): when a course has no image - gradient by the course colour (standard `color` field) and an
      icon (new course field „ყდის ხატულა“, a short list: people, person, question, document, cap...). Used on the
      website cards / course page and in the backend kanban.
- [x] 5.3 Backend, eLearning only (m01-m23, r01-r11, c01-c02), 19.0.1.19.0 - 21.0. Owner changed it on 2026-12-07
      („ისეთი როგორიც დავალებების მართვაში“, „საერთო სურათში არ იყოს ამოვარდნილი“): the look of „დავალებების მართვა“ -
      standard top bar, the task form (white rounded sheet, purple strip, section bars, filled fields, tabs) and the
      task cards; course kanban with a colour bar, icon tile and „გამოქვეყნებულია“ pill; content kanban tile in the
      course colour. Scoped by the body class `o_sh_elearning_app` (small JS on the menu service).
- [ ] 5.4 Check: front-end and back-end JS bundles `node --check` (done 2026-12-07); side-by-side screenshots of every mockup screen
      by the owner / HR; other apps look unchanged.
- Limits: real data / content stays (mockups show sample counts); English text in the mockups is shown in Georgian.

## Milestone 6 — Time off: weekend workers, holidays, future quarters — approved 2026-12-08 („დაიწყე“), D-35
Checked on the live server on 2026-12-08 (a test in the Odoo shell, rolled back):
- 1. Weekend workers: standard Odoo already counts time off by the employee's working schedule („სამუშაო საათები“
  on the card). Mon-Sat leave = 6 days with a Mon-Sat schedule, 5 days with the standard one. All 101 employees
  use one schedule „Standard 40 hours/week“ (Mon-Fri). No code needed.
- [x] 6.1 Make the schedules HR needs (e.g. „ორშ-შაბ“, „ორშ-კვი“, a schedule per shift) and set them on the cards
      of the people who work on Saturday / Sunday. HR gives the list later (owner, 2026-12-08). Configuration only.
      Done 2026-12-09 (owner's list): „ორშ-შაბ 09:00-19:00“ - 9 people (Saturday counted in time off), „ორშ-პარ 09:00-19:00“ - 1,
      „ორშ-პარ 09:00-18:00“ - everyone else and the company default; checked: Mon-Sat leave = 6 / 5 days. The field
      „სამუშაო საათები“ moved to the card's „სამსახური“ tab (`steelhouse_hr` 19.0.1.74.0). The unpaid type keeps
      „კალენდარული დღეებით“ (calendar days, by design).
- [ ] 6.1a Four people of the owner's Mon-Sat list are not in the system and one may be an archived employee
      with a similar name (list in the chat of 2026-12-09, not in git) - HR creates / confirms them, then set „ორშ-შაბ 09:00-19:00“ on their cards.
- [x] 6.2 Public holidays: keep only New Year and Easter. Delete 12 records from „უქმე დღეები“ (2027: შობა, ნათლისღება,
      დედის დღე, 8 მარტი, 9 აპრილი, 9 მაისი, 12 მაისი, 17 მაისი, 26 მაისი, მარიამობა, სვეტიცხოვლობა, გიორგობა).
      Kept: ახალი წელი (1-2.01 of 2026 and 2027), აღდგომა and აღდგომის ორშაბათი (2026, 2027), დიდი პარასკევი and
      დიდი შაბათი (2027). Done 2026-12-08 (backup `*_before_holidays_cleanup.dump`).
- [x] 6.3 Future quarters: the daily job `cron_quarter_allocations` now gives only the current quarter, so a request
      in a later quarter is refused („დღეები არ გაქვთ მინიჭებული“). Change: it also gives the next quarters, up to
      4 periods - the current one and the next ones that start within one year. A request takes the days of the
      quarter its dates fall in (standard Odoo; shown in the test: a July 2027 leave used a July-September allocation).
      Unused days of every quarter still burn at its end. `steelhouse_hr/models/leave_rules.py`, version 19.0.1.72.0,
      D-35. Installed 2026-12-08; 281 future quarters created; a request across two quarters takes each part from
      its own quarter (standard), the balance report splits it the same way.
- Limits: days corrected by hand on the existing quarters stay as they are; if HR changes an employee's quarter start, the
  future quarters already made are not moved.

## Milestone 7 — Courses: a quiz uploaded from a Word file — approved 2026-12-08 („დაიწყე“), installed 19.0.1.26.0
Owner: HR prepares the test in Word (or another document) and uploads it; the questions appear on the course.
Standard checked: eLearning has no quiz import - questions are typed one by one on the content's „ქვიზი“ tab; the
standard „Import“ of Odoo (Excel / CSV) could load `slide.question` with its answers, but only in Odoo's column format
(owner chose Word, 2026-12-08). Custom: D-37. All in `addons/steelhouse_elearning`, version 19.0.1.26.0.
- [x] 7.1 Button „ტესტის ატვირთვა“ on the content form („ქვიზი“ tab) -> window: the file (.docx), „ჩაანაცვლოს არსებული
      კითხვები“ or „დაემატოს ბოლოში“, „ატვირთვა“. Wizard `steelhouse.quiz.import` + access row for the eLearning managers.
- [x] 7.2 File rule (shown in the window, with a sample file to download):
      a question = a paragraph, the answers = the lines under it, an empty line between questions; a number at the start
      („1.“, „1)“) is optional; a right answer starts with „*“; two or more „*“ = a several-answers question
      (`sh_multiple_answers` on). The file is read without a new library (the .docx is a zip with XML; Word's
      automatic numbering is ignored).
- [x] 7.3 Checks before anything is saved: every question has at least 2 answers and at least one „*“; old `.doc`, PDF
      and empty files are refused with a clear message („შეინახეთ Word-ში .docx-ად“); errors list the question number -
      then nothing is loaded. After the upload: „ჩაიტვირთა N კითხვა“.
- [ ] 7.4 Check on the server: a sample file with one-answer and several-answers questions, a file with mistakes,
      a quiz taken as an employee (rolled back); JS / backend bundle `node --check`. Then the owner / HR in the browser.
      Done 2026-12-08 on the server as HR (rolled back): sample = 3 questions (one several-answers), add / replace,
      .pdf and a non-docx refused, button in the form, sample file served (no JS changed); waits for the owner / HR.
- Limits: pictures and tables inside the Word file are not taken (text only); points per try stay as set on the tab.

## Milestone 8 — One font and one style in every app (the Time Off look) — tasks part approved and live 2026-12-09, the rest NOT approved yet
Owner, 2026-12-08: „ყველა აპლიკაცია უნდა იყოს ერთ შრიფტში და ერთ სტილში“; Time Off stays as it is and the tasks part
follows it („დავალებების ნაწილი რომ იყოს მის სტილში“); no big change, nothing moves. Rejected on the way: dark plum
filled board columns, a dark-blue accent with Time Off recoloured. Pictures: `Docs/დავალებები შვებულებების სტილში.html`.
Found: no custom module sets a font (the Georgian text falls to the device's own font, so it differs between Windows,
phones and the website); colours are local variables in about 90 scss files - there is no shared palette.
Standard checked: Odoo Community has no backend theme setting (colours / font); the website theme options cover the
website only; OCA `web_responsive` does not style apps.
- [ ] 8.1 New module `steelhouse_theme` (depends on `web`): one palette (plum `#714b67`, soft `#f3eaf0`, page `#f6f5f7`,
      muted `#8c838b`, card radius / shadow, pill buttons) as shared scss variables, and one font with Georgian letters
      bundled in the module (proposal: Noto Sans Georgian, open licence) for the backend, the login page and the website.
- [x] 8.2 `steelhouse_task_flow`: accent colours -> the shared palette (9 scss files, ~50 places); board column header
      white with a thin coloured bar („დღეს“ red). Status colours and the overdue red stay.
      Owner, 2026-12-09: the dropdown lists too (departments, employees) - the rounded card of the Time Off forms
      (`leave_form_design.scss`, „dropdown lists“) - and the date picker (`date_picker.scss`) in plum instead of
      blue-violet. Pictures: sections 11 - 13 of the same html.
      Done 2026-12-09, 19.0.1.211.0 (owner: „მთელი დავალებების ნაწილი“, „ატვირთე“): every blue-violet colour of the
      module's front-end files moved to the plum hue (260 places, 15 files; status / priority / department palette
      lines untouched) - the colours are still written in each file, NOT shared variables (8.1 is not done); column
      header = white box with a 4px bar in the column's colour, columns one neutral tint; new
      `static/src/dropdowns/dropdowns.scss` (field lists and menus of the tasks apps as the Time Off rounded card, a
      building badge in the departments list); date picker in plum, and its week-day header fixed (the empty
      week-number header cell was shown, so the days stood one column off). Backup
      `steelhouse_20261209_1046_before_task_flow_211_config_app.dump`, old files `task_flow_210_files_20261209_1046`;
      `-u` clean, bundle `node --check` ok, looked at as `demo.manager` (board, home, form, both lists, calendar, approvals).
- [ ] 8.2a The owner looks at the tasks part in the browser (Ctrl+Shift+R); real boards with cards were not looked at
      (the demo users have no tasks). Video manuals and the user manual show the old colours.
- [ ] 8.3 `steelhouse_hr`, `steelhouse_hr_tasks`, `steelhouse_elearning` (backend), later `steelhouse_access`: their local
      colour variables -> the shared palette, so a later change is made in one place. Time Off must look the same after it.
- [ ] 8.4 Deploy: `steelhouse_task_flow` holds undeployed work (`task_edit_lock.py`, commit f87e3a6) - decide with the
      owner whether it goes out together. Look check by the owner on every app; video manuals differ by colour afterwards.
Open: the font (owner picks from 2-3 samples); whether the top bar and the website (courses) take the same accent.

## Milestone 12 — One look in every app: blue, one font, emblem in the top bar (D-41) — live 2026-12-09
- [x] 12.1 Module `steelhouse_theme` 19.0.1.0.0 (colour variables, page tint, dropdown cards, one font - Noto Sans
      Georgian bundled, the company emblem in the top bar).
- [x] 12.2 Colours of `steelhouse_task_flow` (214), `steelhouse_hr` (73), `steelhouse_hr_tasks` (28),
      `steelhouse_elearning` (28) moved to blue; board columns as in the pictures. The changed scss files compile.
- [x] 12.3 Deployed 2026-12-09 (owner: „ატვირთე“): backup `steelhouse_20261209_1148_before_blue_theme.dump`, old files
      `before_blue_files_20261209_1148`; the 43 changed files only (their server copies were equal to git),
      `-i steelhouse_theme -u` of the four modules clean; `setup_config_app.py` (`save`) run again after it; bundle
      `node --check` ok, no style error, the font loads; looked at as `demo.manager`: home, board, task form, both
      lists, date picker, approvals, time off, calendar, employees, all tasks, login page.
- [ ] 12.3a The owner looks at every app in the browser (Ctrl+Shift+R); real boards with cards and the HR / time
      off officer screens were not looked at. Standard pictures of Odoo (empty-state drawings) stay purple.
- [ ] 12.4 Not in scope of 12.1 - 12.2, ask the owner: outline icons instead of FontAwesome. If the company logo
      changes, `static/img/emblem.png` of the module is cut again.

## Milestone 11 — App „კონფიგურაცია“ for the main administrator only — live 2026-12-09, D-40
- [x] 11.1 `deploy/setup_config_app.py` (`save`) on the live server: group, top menu „კონფიგურაცია“, ten configuration
      menus moved under it. Checked with the menus each internal user really loads: only the administrator gets them.
- [ ] 11.2 Tell HR / time off officers / course managers that their configuration menus are gone (D-40, consequences);
      decide with the owner whether any of them joins the group.
- [ ] 11.3 After any `-u` of project / hr / hr_holidays / website_slides / steelhouse_hr_tasks / mail / calendar: run
      the script with `save` again. Milestone 9 („წვდომები“) may take this app over later.

## Milestone 9 — Access app „წვდომები“: roles, access by position for new employees — NOT approved yet
Owner, 2026-12-08: a separate app where access is controlled and a new employee gets access too. Answers: managed by the
system administrator for now; access = what a person sees and what they may do; a new employee gets it by position, automatically.
Standard checked: Odoo „პარამეტრები -> მომხმარებლები“ - rights are set user by user, no template by position, English group
names; OCA `base_user_role` 19.0 (server-backend, Production/Stable, version 19.0.1.3.5) - a role = a set of groups, given
to users with from / to dates; `base_user_role_history` 19.0 keeps who changed what. Neither links a role to a position.
- [ ] 9.1 Install OCA `base_user_role` + `base_user_role_history` into `addons/oca/` (upstream code, not edited).
- [ ] 9.2 New module `steelhouse_access` (depends on `base_user_role`, `hr`): app „წვდომები“ for the administrator, Georgian
      labels; menus „როლები“, „მომხმარებლები“, „თანამდებობები“, „ისტორია“.
- [ ] 9.3 Roles of the company made by a setup script from the groups people have today (თანამშრომელი, განყოფილების უფროსი,
      HR, კურსების მმართველი, ადმინისტრატორი ...) - the list is agreed with the owner first; nobody's access changes on install.
- [ ] 9.4 Position -> roles: field on `hr.job` (and optionally on the department); when an employee gets a user, or the
      position changes, the roles of the position are given; a role added by hand stays.
- [ ] 9.5 Screen „ვის რა აქვს“: a list of people x roles with filters by department / position, and a check
      „თანამდებობის როლი აკლია / ზედმეტია“.
- [ ] 9.6 Leaving (owner 2026-12-08: „კი ესეც გვინდა“): when the „კადრები -> გათავისუფლება“ process of an employee is
      closed (or the employee is archived with a departure reason) - the roles are taken off and the user is archived,
      on the last working day (`sh_hr_last_day`), not earlier. A note is written on the employee card.
- [ ] 9.7 Leaving - tasks (owner: „მისი დავალებები ვისზე გადავა“): a step in the dismissal process „დავალებების გადაბარება“ -
      the list of the person's open tasks (main responsible / assignee / reviewer / open sequence steps / recurring
      templates), a successor chosen for all at once or task by task (default: the department head); the change goes
      through the existing handover (`task_handover.py`), so it is in the report „პასუხისმგებლის ცვლილებები“ with the
      reason „თანამშრომელი წავიდა“. The user is not archived while an open task is still on him. Closed tasks keep his name.
      To decide with the owner: who chooses the successor (HR or the department head), and what happens with time off
      approvals and the deputy role he held.
- [ ] 9.8 Proposed extras (each needs the owner's yes): a temporary role with an end date (deputy, probation); a role
      request that the administrator approves; a monthly list „who has administrator / HR rights“.
Open: 11 files of a teammate on the server in `steelhouse_task_flow` (`conf_role*`, `task_conf_*`, not in git) look like
earlier work on roles - ask the team before 9.2 so the work is not done twice. What a person sees inside tasks (which
departments' tasks) is decided by the task rules of `steelhouse_task_flow`, not by roles - out of scope unless asked.

## Milestone 10 — „დაწყების მოთხოვნა“ decided by the main responsible in „დადასტურებები“ — approved 2026-12-09 (owner in chat), D-39
Owner, 2026-12-09: „იქნებ დადასტურებებში გავუშვათ?“, „მთავარ პასუხისმგებელს უნდა მიუვიდეს დასადასტურებლად“, „წინა თუ
იქნება ღია და დაუდასტურა, შეუძლია მანაც დაიწყოს“. On the live server: 19.0.1.209.0, 2026-12-09 (owner: „ატვირთე“).
- [x] 10.1 The request waits for a decision: asker, date, state (waiting / allowed / refused), who decided, when, refusal
      reason - fields on `project.task` in `models/task_start_request.py`.
- [x] 10.2 Who decides: the main responsible of the main task the step belongs to; a task outside a main task - the main
      responsible of its open previous tasks; without one - the reviewers, then the author; an administrator always.
      Only that person is notified. The asker who is the deciding person gets the permission at once.
- [x] 10.3 „დადასტურებები“: group „დაწყების მოთხოვნები“ in „ჩემი დასადასტურებელი“ (counted in the tab badge) with
      „დაშვება“ / „უარი“ (reason required); my own waiting requests in „ჩემი გაგზავნილი“; decisions in „ისტორია“.
- [x] 10.4 „დაშვება“ = the open previous tasks no longer block the task (start, review, done); the main task still
      waits for all its steps. „უარი“ = it keeps waiting, the asker is told the reason, may ask again after an hour.
- [x] 10.5 Task form: the asker sees who decides / the refusal reason; the deciding person sees „▶ დაშვება“ and a
      button to „დადასტურებები“ for the refusal. Card: „დაწყება მოთხოვნილია“ / „დაწყება დაშვებულია“.
- [x] 10.6 Deployed 2026-12-09: backup `steelhouse_20261208_2209_before_task_flow_209.dump`, the six changed files only
      (old copies in `/var/backups/odoo/task_flow_208_files_*`), `-u` clean, bundle `node --check` ok; a rolled-back run
      on the training test copy: ask -> waits for the main responsible -> refuse -> ask again -> allow -> the step
      starts and finishes while the previous one is open, the main task still waits.
- [ ] 10.6a The owner looks at „დადასტურებები“ in the browser as the main responsible (nobody has seen the screen yet).
- [x] 10.7 Docs synced 2026-12-09 (SPEC B-12 / B-44, data model, standard-first, README, PRD open question 16).
- [ ] 10.8 User manual and video manual 4 still describe the old request (a notification only) - update the text / record again.

## Milestone 13 — Open points of the requirements audit (2026-12-12, client's „ფუნქციონალი“ vs the build) — NOT approved yet
- [ ] 8.5 External backup copy: dumps are only on the server (`/var/backups/odoo`); the company has none elsewhere - where (office PC / NAS / cloud)?
- [ ] 1.3 / 8.9 Archiving an employee leaves his login active (HR cannot deactivate users) - proposed: a standard automated action (employee archived / restored -> user archived / restored); waits for the owner.
- [ ] 1.6 A task given to someone on leave is accepted (owner, 2026-12-12: he does it when back); proposed: a warning on the task form „შვებულებაშია X-მდე“ (no block); waits for the owner.
- [ ] Four active test accounts („ტესტ ილურიძე“ ×3, „ტესტ ტესტ“) with project administrator rights - deactivate; waits for the owner.
- [ ] 95 users still have the shared temporary password - make them change it before launch.
- [ ] `Docs/TO DO.docx` (owner's ~40 remarks on the time off screens, 2026-11-12) - not checked one by one.
- [ ] Partial by the audit, need the owner's answer: daily digest (4.9) and monthly report (7.11) - only weekly exist; a team / department calendar (6.3) - only one's own on the home page; retention rule for personal data (8.10).
- [ ] HR enters the wages on the cards (D-46 shows the own wage in „ჩემი პროფილი“; on 2026-12-12 no card has one); add the profile's „ხელფასი“ to the manual „Odoo პროგრამა კომპიუტერზე“ and the course PDF if the owner agrees.

## Milestone 2 — Housekeeping
- [ ] Remove the demo department and the users `demo.manager` / `demo.employee` / `demo.employee2` from the live server when no more recordings are needed - `deploy/manual_video/cleanup_demo.py` (dry run first).
- [x] Commit the pending changes: `README.md`, `Docs/გეგმა.md`, `deploy/manual_video/v4_sequence.py`, the new docs (c68096d).
- [ ] Decide where the video manuals live (44 MB of mp4; not in git now) - `Docs/ვიდეო მანუალები/`.
- [ ] Remove `deploy/manual_video/t_dom.py` (exploration script).
- [ ] `.claude/settings.json` hook `manual_reminder.py` is called by a relative path - it fails when the shell's current folder is outside the repo; call it by an absolute path or `$CLAUDE_PROJECT_DIR`.

## Not planned at this stage
- Automated tests (D-8).
- A local or staging Odoo instance (D-7).
- Permission to start the next step when the previous one is not on hold (D-6).

## Status
Last session 2026-12-15: on the server - `steelhouse_hr` 19.0.1.76.0 (D-47, Employees → Departments for everyone) and 77.0 (any employee picks any deputy; access error on `version_id` fixed); backups `*_before_hr_76.dump`, `*_before_hr_77.dump`; manuals „შვებულება“ and „თანამშრომლები“ updated with pictures, course PDFs replaced; 20-question employee quiz (`Docs/სახელმძღვანელო/ტესტი - თანამშრომლისთვის.docx`) ready for the course import wizard - not uploaded yet;
next: HR uploads the quiz into the course; users with weak passwords change them;
Last session 2026-12-12: on the server - `steelhouse_hr` 19.0.1.75.0 (D-46, own wage in „ჩემი პროფილი“; backup `steelhouse_20261212_0623_before_hr_75_own_wage.dump`); before it, 2026-12-09: `steelhouse_hr` 19.0.1.74.0 (working hours on the „სამსახური“ tab), three working schedules (6.1), the Employees app groups only for HR (others: „ცნობარი“ and their own card); requirements audit -> Milestone 13; manuals for archiving a departing employee / changing a position in `Docs/სახელმძღვანელო/` (not in git);
next: owner answers Milestone 13 (automated action on archive, leave warning, test accounts, external backup); HR enters wages; 6.1a;
watch out: on 2026-12-09 two shell scripts committed their access tests (an employee archived, his 13 subordinates' manager cleared, two job titles „x“, a phone „555“) - all restored from the audit log the same day, those log entries now show OdooBot; access tests run only in a separate script that rolls back; users created by shell scripts (OdooBot) are listed in `Docs/HR/რეგისტრირებული მომხმარებლები 09.12.2026.xlsx` (not in git).
Last session 2026-12-09 (3): on the server - `steelhouse_theme` 19.0.1.0.0 installed (D-41: blue, one font, emblem), `steelhouse_task_flow` 214, `steelhouse_hr` 73, `steelhouse_hr_tasks` 28, `steelhouse_elearning` 28 (colours only); backup `steelhouse_20261209_1148_before_blue_theme.dump`;
next: owner looks at every app; outline icons were not done (12.4); video manuals and user manuals show the old colours;
watch out: the plum of Milestone 8.2 lived on the server for about five hours and is replaced; `$sh-plum...` variables hold blue values.
Last session 2026-12-09 (2): on the server - `steelhouse_task_flow` 19.0.1.211.0 (tasks part in the Time Off plum, dropdown lists, date picker; Milestone 8.2) and the app „კონფიგურაცია“ for the main administrator only (D-40, `deploy/setup_config_app.py`); backup `steelhouse_20261209_1046_before_task_flow_211_config_app.dump`; the mockup pages of `Docs/` are in git now (bd40dd6);
next: owner looks at the boards / forms and at the new app in the browser; tell HR about the moved configuration menus (11.2);
watch out: the server copy of `steelhouse_task_flow` still differs from git in 8 files (`task_edit_lock.py`, `task_step_assignees.py`, `project_rules.xml`, `task_chat.js`, `task_handover.js`, `main_only_actions.xml`, `__init__.py`, README) plus the teammate's `conf_role*` files - only the changed style files were copied; a changed scss file needs an Odoo restart to reach the browser.
Last session 2026-12-09: on the server - `steelhouse_snow` 19.0.1.1.0 installed (D-38; backup `*_before_snow.dump`), the corrupted `login_brand.png` restored, app icon = the snow-covered logo; `steelhouse_task_flow` 19.0.1.209.0 (D-39, start request decided in „დადასტურებები“; backup `*_before_task_flow_209.dump`); training group 6: tasks SAL-0649 / SAL-0647 (test) with 4 steps (`deploy/setup_training_g6.py`), first step checked by სოფიკო ერაძე; Desktop files `მომხმარებლები და დასწრება.xlsx`, `ტრენინგი 6 - დასწრება.xlsx`; team page „შესათანხმებელი - ერთი სტილი და წვდომები“ (html / pdf / artifact). Committed (a2e1bc3, ba2ce08), merged with the team's 3 commits (their D-37 / Milestone 7 = quiz from Word; ours are D-38, D-39, Milestones 8 - 10) and pushed.
next: owner looks at the snow, the icon and „დაწყების მოთხოვნები“ in the browser; Milestones 8 (one style) and 9 (access app) wait for the owner's approval; delete the „[ტრენინგი]“ tasks after the training;
watch out: `deploy/setup_training_g5.py` / `g6.py` / `setup_training_sales.py` and the mockup pages in `Docs/` are not in git (employee names, big pictures); the test copy's first step (SAL-0646) is already done.
Last session 2026-12-08 (2): `steelhouse_task_flow` 19.0.1.207.0 - 208.0 on the server (backups `*_before_task_flow_207.dump`, `*_before_task_flow_208.dump`), pushed (9e1626a, cf0c0c5); training tasks of group 5 created on the live server (main + 4 steps, each step reviewed by its own doer; a second copy „ტესტი“);
next: owner looks at the switch and the automatic confirmation in the browser (as a step's doer, not as an administrator); delete the „[ტრენინგი]“ tasks after the training;
watch out: D-36 works for every task, not only steps - a doer who is one of several reviewers closes the task alone; the VPN dropped once during the work (the site stayed up).
Last session 2026-12-08: time off (D-35) - `steelhouse_hr` 19.0.1.72.0 on the server (backup `*_before_hr72_future_quarters.dump`): quarters a year ahead (281 created), request split between quarters in the balance; 12 public holidays of 2027 deleted (only New Year and Easter left);
next: HR's list of Saturday / Sunday workers -> schedules on their cards (6.1); owner tries a summer request;
watch out: 11 active employees have no quarter start - no days at all.
Same day, courses (`steelhouse_elearning` 19.0.1.22.0 - 25.0, D-34 updates): „ყდის ხატულა“ hidden, no „Share“, no adding / editing on the website for HR, wider quiz points fields; 4 more translations (`მონაწილეები`...); committed 9cef84e, 3337e7d - not pushed;
next: owner / HR look at the course pages and the quiz tab (Ctrl+Shift+R).
Later the same day: Milestone 7 (D-37) - quiz from a Word file, `steelhouse_elearning` 19.0.1.26.0 - 27.0 on the server (checked as HR, rolled back); 37 more website eLearning terms translated; committed d29ab4e, 07f3d8e - not pushed; teammate: task_flow 207 - 208 (D-36);
next: owner / HR upload a test from Word; HR's list of weekend workers needs the days per person (6.1); `Docs/ტრენინგები/` is untracked - ask before adding.
Last session 2026-12-07 (2): `steelhouse_elearning` 19.0.1.0.0 - 21.0 on the server (D-33 features, D-34 look; backups `*_before_elearning_next.dump`, `*_before_ka_website_slides.dump`); website + eLearning translated (`i18n/ka`, 13 files); committed 33c44eb, aab0d22 (with 4b64c02) - not pushed;
next: owner / HR look at the courses in the browser (website k01-k10, backend in the task-app style), test several-answers questions and the video completion (fullscreen player); HR guide for courses after the owner says so;
watch out: we have no browser session on the server (creating one was refused) - every look check is the owner's; an upgrade that fails leaves the new files on disk with the old DB (19.0.1.19.0 broke the courses for ~2 min) - fix and redeploy at once; ტესტ ვასაძე has no known password; 2027 Christmas holiday (calendar leave id 5) still waits for HR's answer.
Last session 2026-12-07: eLearning installed (`website_slides` + `website`, D-29; backup `steelhouse_20261207_0912_before_elearning.dump`), configured by `deploy/setup_elearning.py`: homepage `/odoo`, login page kept (`website.login_layout` off), HR = time off officers manage courses, menu „სასწავლო კურსები“, courses „ახალი თანამშრომლისთვის“ (4 PDF) and „HR-ისთვის“ (2 PDF);
next: owner / HR open „სასწავლო კურსები“ as an employee and as HR; videos uploaded to YouTube (unlisted) or Google Drive and added by link; company info / internal rules as articles;
watch out: a first run gave every user the eLearning officer group (all have `hr.group_hr_user`) - undone the same hour; after an upgrade of `website` run the script again (login layout); public demo pages of the website (`/contactus`...) exist.
Session before, 2026-12-06: `steelhouse_hr` 19.0.1.71.0 on the server (D-28: time off report cut „სიით“; backup `steelhouse_20261206_1907_before_hr71_leave_list.dump`); docs synced with task_flow 197-201 / hr 70-71; all pushed (c8ab618);
next: owner looks at the „სიით“ cut in the browser (page + PDF, a pending request for „⏳ ელოდება“); then the open items of Milestone 1 / HTTPS (`deploy/https/`, needs owner OK);
watch out: after a deploy Odoo kept serving the old JS bundle - old `/web/assets/%` attachments had to be deleted; phone manual pictures still show Odoo's old icon (D-26); `odoosupport` password was sent in chat - to be changed.
Session before, 2026-12-03: user manuals one per app in `Docs/სახელმძღვანელო/` (+ „Odoo პროგრამა კომპიუტერზე“, „Odoo ტელეფონზე“ with drawn phone screens), teammate's style applied to all;
next: owner checks the manuals; HTTPS for tasks.poladissakhli.ge (`deploy/https/`, needs owner OK) - then push + Android „Install app“; desktop manual still shows the IP;
watch out: შვებულება manual has one yellow placeholder (სურ. 20); თანამშრომლები manual may keep admin leftovers (TOC, refs 2.3-2.6) - owner edits it.
Session before, 2026-12-03: `steelhouse_task_flow` 195-196 (D-23, D-24) committed and pushed after a teammate's 5 commits (`steelhouse_hr` 69, D-22 - our numbers moved to D-23 / D-24); not deployed / not checked on the server (no VPN); training files in `Docs/` left untracked (attendance sheet - personal data);
next: check the server version, deploy 196 with a backup, look at it as a demo user;
Session before, 2026-12-02: `steelhouse_task_flow` 186-194 on the server and in git (D-19, D-20, D-21: whole card lists, „მთავარი დავალებები“, own step in the sequence and on the card, short chat message, app „დავალებების მართვა“); training task ADM-0132 with 12 steps made, user შალვა თეთრაძე added; 56 test tasks deleted (backups in `/var/backups/odoo`, `*_before_*`);
next: look at 186-194 in the browser as demo users, then the owner's answers on the open items of Milestone 1;
watch out: the docs commit 17c4f33 and this note are not pushed; deploys were overlays of the changed files only - 11 files of a teammate on the server are still not in git; ADM-0132 must stay untouched until the training.
Session before, 2026-11-27: „კადრები“ templates 19.0.1.22.0-27.0 (D-14); time off saved again + approver sees it (`steelhouse_hr` 65-68, D-15, D-16); მარიამ ჩილინგარაშვილი both approval levels (data); next: owner test of the HR processes;
watch out: 6 commits after d611d56 on branch `sync-hr`, not pushed; who approves ზეზვა's / მარიამ's own time off - company meeting.
Earlier stages: done, see `Docs/გეგმა.md`.
