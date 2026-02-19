ALTER TABLE model_runs
ADD COLUMN IF NOT EXISTS input_payload_json JSONB NOT NULL DEFAULT '{}'::jsonb;
