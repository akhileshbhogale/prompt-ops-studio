ALTER TABLE eval_suites
    ADD COLUMN IF NOT EXISTS cases_json JSONB NOT NULL DEFAULT '[]'::jsonb;

CREATE TABLE IF NOT EXISTS evaluation_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    eval_suite_id UUID NOT NULL REFERENCES eval_suites(id) ON DELETE CASCADE,
    prompt_version_id UUID NOT NULL REFERENCES prompt_versions(id) ON DELETE CASCADE,
    status VARCHAR(64) NOT NULL DEFAULT 'completed',
    summary_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE eval_results
    ADD COLUMN IF NOT EXISTS evaluation_run_id UUID REFERENCES evaluation_runs(id) ON DELETE CASCADE;

CREATE INDEX IF NOT EXISTS ix_eval_results_evaluation_run_id
    ON eval_results(evaluation_run_id);

