CREATE TABLE IF NOT EXISTS quality_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    prompt_spec_id UUID NOT NULL REFERENCES prompt_specs(id) ON DELETE CASCADE,
    prompt_version_id UUID NOT NULL REFERENCES prompt_versions(id) ON DELETE CASCADE,
    directive_id UUID NOT NULL REFERENCES quality_directives(id) ON DELETE CASCADE,
    input_set_id UUID NOT NULL REFERENCES quality_input_sets(id) ON DELETE CASCADE,
    eval_suite_id UUID REFERENCES eval_suites(id) ON DELETE SET NULL,
    evaluation_run_id UUID REFERENCES evaluation_runs(id) ON DELETE SET NULL,
    status VARCHAR(64) NOT NULL DEFAULT 'completed',
    baseline_summary_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    recommendation VARCHAR(64) NOT NULL DEFAULT 'revise',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quality_runs_use_case_created
    ON quality_runs (use_case_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_quality_runs_prompt_spec_created
    ON quality_runs (prompt_spec_id, created_at DESC);

CREATE TABLE IF NOT EXISTS quality_run_case_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    quality_run_id UUID NOT NULL REFERENCES quality_runs(id) ON DELETE CASCADE,
    model_run_id UUID REFERENCES model_runs(id) ON DELETE SET NULL,
    case_id VARCHAR(255) NOT NULL,
    scenario_type VARCHAR(64) NOT NULL DEFAULT 'normal',
    input_payload_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    output_text TEXT,
    metrics_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    failure_modes_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quality_case_results_run_created
    ON quality_run_case_results (quality_run_id, created_at DESC);
