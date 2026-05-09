"""Initial migration - create all tables

Revision ID: 001_initial
Revises:
Create Date: 2025-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id",               sa.Integer(),     primary_key=True),
        sa.Column("email",            sa.String(255),   nullable=False, unique=True),
        sa.Column("hashed_password",  sa.String(255),   nullable=True),
        sa.Column("full_name",        sa.String(255),   nullable=False),
        sa.Column("phone",            sa.String(30),    nullable=True),
        sa.Column("location",         sa.String(255),   nullable=True),
        sa.Column("linkedin_url",     sa.String(500),   nullable=True),
        sa.Column("github_url",       sa.String(500),   nullable=True),
        sa.Column("portfolio_url",    sa.String(500),   nullable=True),
        sa.Column("google_id",        sa.String(255),   nullable=True, unique=True),
        sa.Column("linkedin_id",      sa.String(255),   nullable=True, unique=True),
        sa.Column("desired_roles",    sa.JSON(),        nullable=True),
        sa.Column("preferred_locations", sa.JSON(),     nullable=True),
        sa.Column("preferred_work_mode", sa.String(20), nullable=True, server_default="remote"),
        sa.Column("salary_min",       sa.Integer(),     nullable=True),
        sa.Column("salary_max",       sa.Integer(),     nullable=True),
        sa.Column("preferred_job_types", sa.JSON(),     nullable=True),
        sa.Column("auto_apply_enabled",   sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("auto_apply_threshold", sa.Integer(), nullable=False, server_default="85"),
        sa.Column("approval_threshold",   sa.Integer(), nullable=False, server_default="70"),
        sa.Column("daily_apply_limit",    sa.Integer(), nullable=False, server_default="20"),
        sa.Column("is_active",  sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("is_admin",   sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"])

    # ── jobs ─────────────────────────────────────────────────────────────────
    op.create_table(
        "jobs",
        sa.Column("id",          sa.Integer(),     primary_key=True),
        sa.Column("external_id", sa.String(255),   nullable=False, unique=True),
        sa.Column("source",      sa.String(100),   nullable=False),
        sa.Column("source_url",  sa.String(1000),  nullable=False),
        sa.Column("title",       sa.String(500),   nullable=False),
        sa.Column("company",     sa.String(255),   nullable=False),
        sa.Column("location",    sa.String(255),   nullable=True),
        sa.Column("work_mode",   sa.String(20),    nullable=True),
        sa.Column("job_type",    sa.String(30),    nullable=True),
        sa.Column("salary_min",  sa.Integer(),     nullable=True),
        sa.Column("salary_max",  sa.Integer(),     nullable=True),
        sa.Column("salary_currency", sa.String(10), nullable=True, server_default="USD"),
        sa.Column("description", sa.Text(),        nullable=True),
        sa.Column("requirements",    sa.JSON(),    nullable=True),
        sa.Column("required_skills", sa.JSON(),    nullable=True),
        sa.Column("nice_to_have",    sa.JSON(),    nullable=True),
        sa.Column("experience_years_min", sa.Integer(), nullable=True),
        sa.Column("experience_years_max", sa.Integer(), nullable=True),
        sa.Column("education_required",   sa.String(100), nullable=True),
        sa.Column("is_active",   sa.Boolean(),     nullable=False, server_default="true"),
        sa.Column("posted_at",   sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at",  sa.DateTime(timezone=True), nullable=True),
        sa.Column("crawled_at",  sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_jobs_external_id", "jobs", ["external_id"])

    # ── resumes ───────────────────────────────────────────────────────────────
    op.create_table(
        "resumes",
        sa.Column("id",          sa.Integer(),    primary_key=True),
        sa.Column("user_id",     sa.Integer(),    sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("filename",    sa.String(255),  nullable=False),
        sa.Column("file_url",    sa.String(1000), nullable=False),
        sa.Column("file_size",   sa.Integer(),    nullable=True),
        sa.Column("raw_text",    sa.Text(),       nullable=True),
        sa.Column("parsed_data", sa.JSON(),       nullable=True),
        sa.Column("skills",      sa.JSON(),       nullable=True),
        sa.Column("experience",  sa.JSON(),       nullable=True),
        sa.Column("education",   sa.JSON(),       nullable=True),
        sa.Column("certifications", sa.JSON(),    nullable=True),
        sa.Column("languages",   sa.JSON(),       nullable=True),
        sa.Column("ats_score",   sa.Float(),      nullable=True),
        sa.Column("ats_feedback", sa.JSON(),      nullable=True),
        sa.Column("is_primary",  sa.Boolean(),    nullable=False, server_default="false"),
        sa.Column("created_at",  sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at",  sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_resumes_user_id", "resumes", ["user_id"])

    # ── applications ──────────────────────────────────────────────────────────
    op.create_table(
        "applications",
        sa.Column("id",              sa.Integer(), primary_key=True),
        sa.Column("user_id",         sa.Integer(), sa.ForeignKey("users.id",   ondelete="CASCADE"),   nullable=False),
        sa.Column("job_id",          sa.Integer(), sa.ForeignKey("jobs.id",    ondelete="CASCADE"),   nullable=False),
        sa.Column("resume_id",       sa.Integer(), sa.ForeignKey("resumes.id", ondelete="SET NULL"),  nullable=True),
        sa.Column("match_score",     sa.Float(),   nullable=False, server_default="0"),
        sa.Column("match_breakdown", sa.JSON(),    nullable=True),
        sa.Column("missing_skills",  sa.JSON(),    nullable=True),
        sa.Column("cover_letter",    sa.Text(),    nullable=True),
        sa.Column("status",          sa.String(30), nullable=False, server_default="pending"),
        sa.Column("applied_at",      sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_auto_applied", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("notes",           sa.Text(),    nullable=True),
        sa.Column("interview_date",  sa.DateTime(timezone=True), nullable=True),
        sa.Column("offer_amount",    sa.Integer(), nullable=True),
        sa.Column("created_at",      sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at",      sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_applications_user_id", "applications", ["user_id"])
    op.create_index("ix_applications_job_id",  "applications", ["job_id"])
    op.create_index("ix_applications_status",  "applications", ["status"])


def downgrade() -> None:
    op.drop_table("applications")
    op.drop_table("resumes")
    op.drop_table("jobs")
    op.drop_table("users")
