CREATE TABLE IF NOT EXISTS output_schemas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    version VARCHAR(64) NOT NULL,
    schema_json JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_output_schemas_name_version
    ON output_schemas(name, version);

ALTER TABLE prompt_specs
    ADD COLUMN IF NOT EXISTS output_schema_id UUID REFERENCES output_schemas(id);

CREATE INDEX IF NOT EXISTS ix_prompt_specs_output_schema_id
    ON prompt_specs(output_schema_id);

