CREATE TABLE IF NOT EXISTS quality_optimization_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    quality_run_id UUID NOT NULL REFERENCES quality_runs(id) ON DELETE CASCADE,
    source_prompt_version_id UUID NOT NULL REFERENCES prompt_versions(id) ON DELETE CASCADE,
    best_candidate_prompt_version_id UUID NOT NULL REFERENCES prompt_versions(id) ON DELETE CASCADE,
    candidate_scores_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    applied_strategies_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    feedback_priority VARCHAR(32) NOT NULL DEFAULT 'high',
    recommendation VARCHAR(64) NOT NULL DEFAULT 'revise_candidate',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_quality_optimization_runs_quality_run
    ON quality_optimization_runs (quality_run_id, created_at DESC);
