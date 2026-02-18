CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS use_cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(128) NOT NULL,
    objective TEXT NOT NULL,
    constraints_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    risk_tier VARCHAR(64) NOT NULL DEFAULT 'medium',
    owner_team VARCHAR(128),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prompt_specs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    schema_id VARCHAR(255),
    instruction_blocks JSONB NOT NULL DEFAULT '[]'::jsonb,
    tool_policy JSONB NOT NULL DEFAULT '{}'::jsonb,
    rag_policy JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt_spec_id UUID NOT NULL REFERENCES prompt_specs(id) ON DELETE CASCADE,
    semantic_version VARCHAR(64) NOT NULL,
    text_template TEXT NOT NULL,
    variables JSONB NOT NULL DEFAULT '[]'::jsonb,
    parent_version_id UUID REFERENCES prompt_versions(id),
    mutation_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(64) NOT NULL DEFAULT 'draft',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_prompt_versions_semver
    ON prompt_versions(prompt_spec_id, semantic_version);

CREATE TABLE IF NOT EXISTS model_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt_version_id UUID NOT NULL REFERENCES prompt_versions(id) ON DELETE CASCADE,
    model_provider VARCHAR(64) NOT NULL,
    model_name VARCHAR(128) NOT NULL,
    params_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    input_hash VARCHAR(128),
    output_text TEXT,
    tokens_in INT,
    tokens_out INT,
    latency_ms INT,
    cost_usd NUMERIC(10, 6),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS eval_suites (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    dataset_ref TEXT NOT NULL,
    metric_defs_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    judge_config_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS eval_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID NOT NULL REFERENCES model_runs(id) ON DELETE CASCADE,
    metric_name VARCHAR(128) NOT NULL,
    score NUMERIC(10, 6) NOT NULL,
    confidence NUMERIC(10, 6),
    failure_tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    judge_trace_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS experiments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    use_case_id UUID NOT NULL REFERENCES use_cases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    variants_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    allocation_strategy VARCHAR(64) NOT NULL DEFAULT 'ab_test',
    winner_version_id UUID REFERENCES prompt_versions(id),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS feedback_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id UUID REFERENCES model_runs(id) ON DELETE SET NULL,
    user_id VARCHAR(255),
    rating SMALLINT,
    edit_distance NUMERIC(10, 4),
    correction_text TEXT,
    decision VARCHAR(64),
    context_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

