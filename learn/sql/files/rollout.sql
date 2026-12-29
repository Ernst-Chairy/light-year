-- Light-Year fictional overseas rollout; create a NEW SQLite database.
-- Same task, budget, expense and risk rows as the Learn project delivery course.
PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE tasks (
  task_id TEXT PRIMARY KEY, baseline_workdays INTEGER NOT NULL CHECK (baseline_workdays > 0),
  owner_role TEXT NOT NULL, deliverable TEXT NOT NULL
);
CREATE TABLE dependencies (
  task_id TEXT NOT NULL REFERENCES tasks(task_id),
  predecessor_id TEXT NOT NULL REFERENCES tasks(task_id),
  PRIMARY KEY (task_id, predecessor_id), CHECK (task_id <> predecessor_id)
);
CREATE TABLE budget (
  task_id TEXT PRIMARY KEY REFERENCES tasks(task_id),
  baseline_cny INTEGER NOT NULL CHECK (baseline_cny >= 0),
  remaining_base_cny INTEGER NOT NULL CHECK (remaining_base_cny >= 0)
);
CREATE TABLE expenses (
  expense_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(task_id),
  posted_day INTEGER NOT NULL, description TEXT NOT NULL,
  amount_cny INTEGER NOT NULL CHECK (amount_cny >= 0)
);
CREATE TABLE risks (
  risk_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(task_id),
  event TEXT NOT NULL, trigger TEXT NOT NULL, impact TEXT NOT NULL,
  owner TEXT NOT NULL, response TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE task_status (
  task_id TEXT PRIMARY KEY REFERENCES tasks(task_id), as_of_day INTEGER NOT NULL,
  baseline_finish_day INTEGER NOT NULL, forecast_finish_day INTEGER NOT NULL,
  actual_finish_day INTEGER, status TEXT NOT NULL CHECK (status IN ('done','in_progress','pending'))
);
INSERT INTO tasks VALUES ('A', 2, 'site lead', 'site clearance');
INSERT INTO tasks VALUES ('B', 4, 'supplier', 'delivery receipt');
INSERT INTO tasks VALUES ('C', 3, 'training lead', 'trained operators');
INSERT INTO tasks VALUES ('D', 2, 'integration lead', 'signed integration tests');
INSERT INTO tasks VALUES ('E', 1, 'operations lead', 'handover acceptance');
INSERT INTO dependencies VALUES ('B', 'A');
INSERT INTO dependencies VALUES ('C', 'A');
INSERT INTO dependencies VALUES ('D', 'B');
INSERT INTO dependencies VALUES ('D', 'C');
INSERT INTO dependencies VALUES ('E', 'D');
INSERT INTO budget VALUES ('A', 5000, 0);
INSERT INTO budget VALUES ('B', 26000, 6000);
INSERT INTO budget VALUES ('C', 6000, 0);
INSERT INTO budget VALUES ('D', 9000, 9000);
INSERT INTO budget VALUES ('E', 2000, 2000);
INSERT INTO expenses VALUES ('X01', 'A', 1, 'site survey', 3000);
INSERT INTO expenses VALUES ('X02', 'A', 2, 'site preparation', 2000);
INSERT INTO expenses VALUES ('X03', 'B', 2, 'supplier deposit', 20000);
INSERT INTO expenses VALUES ('X04', 'C', 4, 'trainer fee', 4000);
INSERT INTO expenses VALUES ('X05', 'C', 5, 'training materials', 2000);
INSERT INTO risks VALUES ('R01', 'B', 'delivery slips', 'supplier confirms revised arrival', '3 workdays', 'supplier lead', 'obtain written ETA and price acceleration', 'issue');
INSERT INTO risks VALUES ('R02', 'D', 'integration test fails', 'test results outside acceptance limits', 'acceptance delayed', 'integration lead', 'retain test checklist and agree corrective steps', 'open');
INSERT INTO risks VALUES ('R03', 'E', 'sign-off unavailable', 'approver travel not covered', 'handover delayed', 'project lead', 'confirm authorised deputy before day 9', 'open');
INSERT INTO task_status VALUES ('A', 5, 2, 2, 2, 'done');
INSERT INTO task_status VALUES ('B', 5, 6, 9, NULL, 'in_progress');
INSERT INTO task_status VALUES ('C', 5, 5, 5, 5, 'done');
INSERT INTO task_status VALUES ('D', 5, 8, 11, NULL, 'pending');
INSERT INTO task_status VALUES ('E', 5, 9, 12, NULL, 'pending');
COMMIT;
