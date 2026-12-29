# Project delivery learning data
All records are synthetic and denominated in CNY. They extend the public Career rollout exercise; tasks.csv is byte-identical to career/files/rollout-tasks.csv. Time is measured as elapsed workdays, start 0, contractual handover by elapsed day 10. No public holiday or shared-resource constraints in this exercise.
- tasks: immutable baseline; task is the unique ID, predecessors use |, days are positive.
- budget: task_id is unique, baseline full-task planned cost, remaining_base is estimated future base expenditure at end of workday 5; excludes contingency acceleration and service losses. Baseline and remaining are not actual costs.
- expenses: one posted fictional expense per unique expense_id; amounts are incurred direct expenses at the checkpoint. No taxes, FX, reversals or missing values in this small case. An actual invoice is not proof of task completion.
- risks: example register with triggers, owners, response and status; R01 is already an issue, not a future probability. No estimated probabilities are supplied.
Generate with python scripts/build_project_management.py; --check verifies text and downloads. Each scenario uses the same task graph and reconciles budget/expense estimates. Development must preserve canonical paths, keep the exercise fictional, and not imply that a learner actually managed a real delivery.
