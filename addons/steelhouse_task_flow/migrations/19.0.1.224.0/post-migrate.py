"""„განახლებული“ on the step card: tasks already resumed before 19.0.1.224.0 (their last hold / resume
event is a resume and they are not on hold now) get the mark."""


def migrate(cr, version):
    cr.execute("""
        UPDATE project_task t SET sh_resumed = TRUE
          FROM (SELECT DISTINCT ON (task_id) task_id, kind FROM sh_task_flow_event
                 WHERE kind IN ('hold', 'resume') ORDER BY task_id, date DESC, id DESC) e,
               project_task_type s
         WHERE e.task_id = t.id AND e.kind = 'resume' AND s.id = t.stage_id
           AND COALESCE(s.sh_kind, '') != 'on_hold' AND t.state NOT IN ('1_done', '1_canceled')
    """)
