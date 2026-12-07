"""Tests for flg status command."""

import json
import os

from typer.testing import CliRunner

from flg.cli import app

runner = CliRunner()


def test_status_reads_legacy_state_schema(tmp_path):
    """Status should work on legacy skill-written state files via compatibility reader."""
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        flg_dir = tmp_path / ".flg"
        flg_dir.mkdir()
        legacy_state = {
            "project_name": "Legacy Status Project",
            "created": "2026-07-01",
            "updated": "2026-07-02",
            "phase": "legacy-phase",
            "version": "0.1.0",
            "pending_patches": [],
        }
        (flg_dir / "state.json").write_text(json.dumps(legacy_state, ensure_ascii=False), encoding="utf-8")
        (flg_dir / "CONTRACT.md").write_text("# Contract", encoding="utf-8")

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "Legacy Status Project" in result.output
        assert "legacy-phase" in result.output
        assert "0.1.0" in result.output
    finally:
        os.chdir(old_cwd)


def test_status_does_not_warn_on_merged_patches(tmp_path):
    """Merged/rejected/superseded patches must NOT trigger the 'pending' warning.

    Regression for 发现 16/4: status used to scan .flg/patches/ and warn
    '⚠ pending patches' for ANY patch file, even after it was merged or
    rejected. Only pending_review patches should trigger the warning.
    """
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        flg_dir = tmp_path / ".flg"
        patches_dir = flg_dir / "patches"
        patches_dir.mkdir(parents=True)
        legacy_state = {
            "project_name": "Merged Patch Project",
            "created": "2026-07-01",
            "updated": "2026-07-02",
            "phase": "execution",
            "version": "0.1.0",
            "pending_patches": [
                {
                    "patch_id": "closeout-20260701-merged",
                    "risk_level": "medium",
                    "source_command": "flg closeout",
                    "created_at": "2026-07-01",
                    "status": "merged",
                },
                {
                    "patch_id": "frame-20260701-rejected",
                    "risk_level": "low",
                    "source_command": "flg frame",
                    "created_at": "2026-07-01",
                    "status": "rejected",
                },
            ],
        }
        (flg_dir / "state.json").write_text(json.dumps(legacy_state, ensure_ascii=False), encoding="utf-8")
        (flg_dir / "CONTRACT.md").write_text("# Contract", encoding="utf-8")

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        # No pending_review patches → must NOT show the ⚠ warning
        assert "⚠" not in result.output
        assert "No pending patches needing review" in result.output
        # Closed patches shown as audit summary
        assert "merged" in result.output.lower()
        assert "rejected" in result.output.lower()
    finally:
        os.chdir(old_cwd)


def test_status_warns_on_pending_review_patches(tmp_path):
    """pending_review patches must still trigger the warning."""
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        flg_dir = tmp_path / ".flg"
        patches_dir = flg_dir / "patches"
        patches_dir.mkdir(parents=True)
        legacy_state = {
            "project_name": "Pending Review Project",
            "created": "2026-07-01",
            "updated": "2026-07-02",
            "phase": "execution",
            "version": "0.1.0",
            "pending_patches": [
                {
                    "patch_id": "closeout-20260702-pending",
                    "risk_level": "medium",
                    "source_command": "flg closeout",
                    "created_at": "2026-07-02",
                    "status": "pending_review",
                },
            ],
        }
        (flg_dir / "state.json").write_text(json.dumps(legacy_state, ensure_ascii=False), encoding="utf-8")
        (flg_dir / "CONTRACT.md").write_text("# Contract", encoding="utf-8")

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        # Assert the lifecycle behavior, not Rich's platform-dependent table
        # cell rendering, which may truncate the literal status value.
        assert "⚠" in result.output
        assert "1 pending patch" in result.output
        assert "needing review" in result.output
    finally:
        os.chdir(old_cwd)


def test_status_uses_patch_header_status_not_nested_candidate_status(tmp_path):
    """Nested candidate statuses must not reopen a rejected patch."""
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        flg_dir = tmp_path / ".flg"
        patches_dir = flg_dir / "patches"
        patches_dir.mkdir(parents=True)
        state = {
            "project_name": "Nested Status Project",
            "created": "2026-07-01",
            "updated": "2026-07-02",
            "phase": "execution",
            "version": "0.1.0",
            "pending_patches": [],
        }
        (flg_dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
        (flg_dir / "CONTRACT.md").write_text("# Contract", encoding="utf-8")
        (patches_dir / "closeout-rejected.patch.md").write_text(
            "patch_id: closeout-rejected\n"
            "status: rejected\n\n"
            "## Candidate Decision\n"
            "status: pending_review\n",
            encoding="utf-8",
        )

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "⚠" not in result.output
        assert "No pending patches needing review" in result.output
    finally:
        os.chdir(old_cwd)


def test_status_reports_pending_captures_separately_from_patches(tmp_path):
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        runner.invoke(app, ["init", "Capture Status Project"])
        capture = runner.invoke(
            app,
            [
                "capture", "add",
                "--claim", "Keep the pilot narrow",
                "--rationale", "Evidence is still limited",
            ],
        )
        assert capture.exit_code == 0

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "No pending patches needing review" in result.output
        assert "1 pending capture" in result.output
        assert "judgment review" in result.output
    finally:
        os.chdir(old_cwd)


def test_status_reports_live_formal_decision_counts_and_archive(tmp_path):
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        assert runner.invoke(app, ["init", "Live Decision Status"]).exit_code == 0
        (tmp_path / "DECISIONS.md").write_text(
            "# Decisions\n\n"
            "## D-002 | Keep local ledger\n\n"
            "### Status\nconfirmed\n\n"
            "### Final Decision\nKeep local ledger.\n\n"
            "## D-003 | Evaluate optional adapter\n\n"
            "### Status\nhypothesis；现存来源边界以本次审计补核为准\n\n"
            "### Final Decision\nTest optional adapter.\n",
            encoding="utf-8",
        )
        (tmp_path / "DECISIONS-ARCHIVE.md").write_text(
            "# Archived\n\n## D-001 | Old entry\n\n### Status\nhypothesis\n",
            encoding="utf-8",
        )

        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0, result.output
        assert "Formal decisions (DECISIONS.md): 2" in result.output
        assert "confirmed=1" in result.output
        assert "hypothesis=1" in result.output
        assert "archived: 1" in result.output
    finally:
        os.chdir(old_cwd)
