"""Add email_analyses, detection_indicators, and analysis_results tables.

Revision ID: 0002_analysis_persistence
Revises: 0001_initial
Create Date: 2026-12-02 16:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0002_analysis_persistence"
down_revision: Union[str, Sequence[str], None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create metadata-only analysis persistence tables."""
    op.create_table(
        "email_analyses",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("sender_email", sa.String(length=320), nullable=False),
        sa.Column("sender_display_name", sa.String(length=255), nullable=True),
        sa.Column("subject", sa.String(length=500), nullable=False),
        sa.Column("submission_method", sa.String(length=16), nullable=False),
        sa.Column("rule_risk_score", sa.Integer(), nullable=False),
        sa.Column("rule_risk_level", sa.String(length=16), nullable=False),
        sa.Column("ml_predicted_label", sa.Integer(), nullable=True),
        sa.Column("ml_phishing_probability", sa.Float(), nullable=True),
        sa.Column("final_risk_score", sa.Integer(), nullable=False),
        sa.Column("final_risk_level", sa.String(length=16), nullable=False),
        sa.Column("agreement_status", sa.String(length=32), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_email_analyses_created_at"), "email_analyses", ["created_at"], unique=False)
    op.create_index(op.f("ix_email_analyses_final_risk_level"), "email_analyses", ["final_risk_level"], unique=False)
    op.create_index(op.f("ix_email_analyses_sender_email"), "email_analyses", ["sender_email"], unique=False)
    op.create_index(op.f("ix_email_analyses_user_id"), "email_analyses", ["user_id"], unique=False)

    op.create_table(
        "detection_indicators",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("analysis_id", sa.Integer(), nullable=False),
        sa.Column("rule_id", sa.String(length=32), nullable=False),
        sa.Column("indicator_type", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("evidence", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["analysis_id"], ["email_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_detection_indicators_analysis_id"), "detection_indicators", ["analysis_id"], unique=False)
    op.create_index(op.f("ix_detection_indicators_rule_id"), "detection_indicators", ["rule_id"], unique=False)

    op.create_table(
        "analysis_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("analysis_id", sa.Integer(), nullable=False),
        sa.Column("rule_engine_result", sa.JSON(), nullable=False),
        sa.Column("ml_result", sa.JSON(), nullable=False),
        sa.Column("combined_decision", sa.JSON(), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["analysis_id"], ["email_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("analysis_id"),
    )
    op.create_index(op.f("ix_analysis_results_analysis_id"), "analysis_results", ["analysis_id"], unique=True)


def downgrade() -> None:
    """Drop analysis persistence tables."""
    op.drop_index(op.f("ix_analysis_results_analysis_id"), table_name="analysis_results")
    op.drop_table("analysis_results")

    op.drop_index(op.f("ix_detection_indicators_rule_id"), table_name="detection_indicators")
    op.drop_index(op.f("ix_detection_indicators_analysis_id"), table_name="detection_indicators")
    op.drop_table("detection_indicators")

    op.drop_index(op.f("ix_email_analyses_user_id"), table_name="email_analyses")
    op.drop_index(op.f("ix_email_analyses_sender_email"), table_name="email_analyses")
    op.drop_index(op.f("ix_email_analyses_final_risk_level"), table_name="email_analyses")
    op.drop_index(op.f("ix_email_analyses_created_at"), table_name="email_analyses")
    op.drop_table("email_analyses")
