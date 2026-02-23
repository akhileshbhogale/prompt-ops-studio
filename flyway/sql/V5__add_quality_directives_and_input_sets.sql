CREATE TABLE IF NOT EXISTS quality_directives (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    metrics_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    decision_policy_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    judge_config_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    optimization_strategy_map_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quality_directives_use_case_created
    ON quality_directives (use_case_id, created_at DESC);

CREATE TABLE IF NOT EXISTS quality_input_sets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    inputs_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quality_input_sets_use_case_created
    ON quality_input_sets (use_case_id, created_at DESC);
