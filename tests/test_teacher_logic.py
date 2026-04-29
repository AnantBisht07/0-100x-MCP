"""Unit tests for the deterministic teacher assistant logic."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from teacher_logic import (
    BASE_DIR,
    aggregate_weak_topics_for_batch,
    build_missing_assignment_report,
    build_revision_topic_recommendation,
    build_topic_weakness_report,
    find_at_risk_students_for_batch,
    load_students,
)


def test_load_students_returns_expected_records() -> None:
    """The fixture dataset should load successfully."""

    students = load_students()

    assert len(students) == 8
    assert {student["student_id"] for student in students} >= {"S001", "S002", "S008"}


def test_load_students_handles_missing_file_gracefully(tmp_path: Path) -> None:
    """Missing files should not crash the logic layer."""

    missing_file = tmp_path / "missing.json"

    assert load_students(missing_file) == []


def test_find_at_risk_students_for_batch_a() -> None:
    """Batch A should include both high and medium risk students."""

    at_risk_students = find_at_risk_students_for_batch("batch-a")
    risk_by_student = {student["student_id"]: student for student in at_risk_students}

    assert list(risk_by_student) == ["S002", "S003"]
    assert risk_by_student["S002"]["risk_level"] == "High Risk"
    assert len(risk_by_student["S002"]["risk_reasons"]) == 3
    assert risk_by_student["S003"]["risk_level"] == "Medium Risk"


def test_topic_weakness_report_aggregates_batch_a() -> None:
    """Weak-topic counts should be aggregated and sorted deterministically."""

    report = build_topic_weakness_report("batch-a")

    assert report["batch"] == "batch-a"
    assert report["total_students"] == 4
    assert report["weak_topics"]["functions"] == 2
    assert report["recommended_revision_order"][0] == "functions"


def test_missing_assignment_report_for_batch_a() -> None:
    """Missing assignment reporting should surface the correct students."""

    report = build_missing_assignment_report("batch-a")

    assert report["total_count"] == 2
    assert [student["student_id"] for student in report["students_with_missing_assignments"]] == [
        "S002",
        "S003",
    ]


def test_revision_topic_recommendation_for_batch_b() -> None:
    """Top revision topics should come from weak-topic frequency."""

    recommendation = build_revision_topic_recommendation("batch-b", max_topics=3)

    assert recommendation["batch"] == "batch-b"
    assert recommendation["recommended_topics"][:2] == ["functions", "loops"]
    assert len(recommendation["recommended_topics"]) == 3


def test_aggregate_weak_topics_for_batch_b() -> None:
    """The raw topic aggregation helper should match the known dataset."""

    weak_topics = aggregate_weak_topics_for_batch("batch-b")

    assert weak_topics["functions"] == 3
    assert weak_topics["loops"] == 2
    assert weak_topics["debugging"] == 1


def test_project_root_constant_points_to_current_project() -> None:
    """The server module should resolve file paths from the project directory."""

    assert BASE_DIR == PROJECT_ROOT
