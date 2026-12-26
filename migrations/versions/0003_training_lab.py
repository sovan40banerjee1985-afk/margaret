from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def _timestamps():
    return [sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False)]


def upgrade():
    op.create_table("counterfactual_runs",
        sa.Column("id", sa.Uuid(), primary_key=True), *_timestamps(),
        sa.Column("scenario_id", sa.Uuid(), sa.ForeignKey("scenarios.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("model_name", sa.String(160), nullable=False),
        sa.Column("dataset_version", sa.String(40), nullable=False),
        sa.Column("initial_state", sa.JSON(), nullable=False), sa.Column("result", sa.JSON(), nullable=False))
    op.create_index("ix_counterfactual_runs_scenario_id", "counterfactual_runs", ["scenario_id"])
    op.create_table("benchmark_runs",
        sa.Column("id", sa.Uuid(), primary_key=True), *_timestamps(),
        sa.Column("model_name", sa.String(160), nullable=False), sa.Column("model_config", sa.JSON(), nullable=False),
        sa.Column("dataset_version", sa.String(40), nullable=False), sa.Column("app_version", sa.String(40), nullable=False),
        sa.Column("status", sa.String(16), nullable=False), sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True)), sa.Column("summary", sa.JSON(), nullable=False))
    op.create_table("benchmark_case_results",
        sa.Column("id", sa.Uuid(), primary_key=True), *_timestamps(),
        sa.Column("run_id", sa.Uuid(), sa.ForeignKey("benchmark_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("case_id", sa.String(40), nullable=False), sa.Column("category", sa.String(40), nullable=False),
        sa.Column("passed", sa.Boolean(), nullable=False), sa.Column("latency_ms", sa.Float()),
        sa.Column("response", sa.Text()), sa.Column("checks", sa.JSON(), nullable=False), sa.Column("error", sa.Text()))
    op.create_index("ix_benchmark_case_results_run_id", "benchmark_case_results", ["run_id"])
    op.create_index("ix_benchmark_case_results_case_id", "benchmark_case_results", ["case_id"])
    op.create_index("ix_benchmark_case_results_category", "benchmark_case_results", ["category"])


def downgrade():
    op.drop_table("benchmark_case_results")
    op.drop_table("benchmark_runs")
    op.drop_table("counterfactual_runs")
