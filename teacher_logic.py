"""Core classroom logic for the AI Teacher Assistant MCP server.

This module keeps the plain Python logic separate from the MCP decorators in
server.py. That separation makes the code easier to teach, test, and reuse.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# These aliases make the function signatures easier for beginners to read.
JSONDict = dict[str, Any]
StudentRecord = dict[str, Any]

# Keep all file paths in one place so the rest of the code does not hardcode
# filenames again and again.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STUDENTS_FILE = DATA_DIR / "students.json"
SYLLABUS_FILE = DATA_DIR / "syllabus.md"
RUBRIC_FILE = DATA_DIR / "rubric.md"

# We sort risk labels using this mapping because alphabetic order would put
# "High Risk" after "Low Risk", which is not what a teacher wants to see.
RISK_PRIORITY = {
    "High Risk": 0,
    "Medium Risk": 1,
    "Low Risk": 2,
}

# This is a tiny local "teaching knowledge base". For each weak topic, we store
# a ready-made revision activity, a practice task, and a quick oral check.
TOPIC_SUPPORT_LIBRARY: dict[str, JSONDict] = {
    "variables": {
        "revision_activity": "Review variable assignment, naming, and type conversion with short examples.",
        "practice_task": "Create five variables for a student report and print them in a neat summary.",
        "quick_check": "Ask the student to explain the difference between a string and an integer.",
    },
    "data types": {
        "revision_activity": "Compare strings, integers, floats, and booleans using a simple reference table.",
        "practice_task": "Classify ten example values into the correct Python data type.",
        "quick_check": "Ask the student what type Python would assign to 3.14 and True.",
    },
    "conditionals": {
        "revision_activity": "Work through `if`, `elif`, and `else` decisions using everyday classroom examples.",
        "practice_task": "Write a small program that prints feedback based on a quiz score range.",
        "quick_check": "Ask the student when to use `elif` instead of another separate `if`.",
    },
    "loops": {
        "revision_activity": "Dry-run `for` and `while` loops line by line using a trace table.",
        "practice_task": "Write a loop that prints attendance reminders for five students.",
        "quick_check": "Ask the student to explain how many times a sample `for` loop will run.",
    },
    "functions": {
        "revision_activity": "Rewrite repeated code into reusable functions with parameters and return values.",
        "practice_task": "Create a function that accepts marks and returns pass or revise feedback.",
        "quick_check": "Ask the student why functions make programs easier to read and reuse.",
    },
    "lists": {
        "revision_activity": "Practice list indexing, slicing, appending, and iteration with short examples.",
        "practice_task": "Store quiz marks in a list and calculate the average using a loop.",
        "quick_check": "Ask the student what `scores[0]` means in a list named `scores`.",
    },
    "dictionaries": {
        "revision_activity": "Use key-value examples to show lookup, update, and iteration in dictionaries.",
        "practice_task": "Build a dictionary for one student with name, batch, and attendance.",
        "quick_check": "Ask the student when a dictionary is more useful than a list.",
    },
    "debugging": {
        "revision_activity": "Read simple error messages and fix bugs by checking one line at a time.",
        "practice_task": "Correct a short buggy script with a syntax error and a wrong variable name.",
        "quick_check": "Ask the student what they should read first when Python shows an error.",
    },
    "mini project planning": {
        "revision_activity": "Break a larger task into input, process, output, and testing steps.",
        "practice_task": "Draft a mini project plan for a student grade tracker.",
        "quick_check": "Ask the student to name the first three steps before writing project code.",
    },
}

# Helper functions:
# These hold the real classroom logic as plain Python.
# We keep them separate so they are easier to read, reuse, and unit test.


def normalize_batch(batch: str) -> str:
    """Normalize a batch identifier for reliable comparisons."""

    return batch.strip().lower()


def clone_student(student: StudentRecord) -> StudentRecord:
    """Return a JSON-serializable copy of one student record."""

    return {
        "student_id": str(student.get("student_id", "")),
        "name": str(student.get("name", "")),
        "batch": str(student.get("batch", "")),
        "attendance_percent": int(student.get("attendance_percent", 0)),
        "average_quiz_score": int(student.get("average_quiz_score", 0)),
        "missing_assignments": int(student.get("missing_assignments", 0)),
        "weak_topics": [str(topic) for topic in student.get("weak_topics", [])],
    }


def load_students(data_path: Path = STUDENTS_FILE) -> list[StudentRecord]:
    """Load student data from JSON and return an empty list on failure."""

    try:
        raw_text = data_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError:
        return []

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return []

    if not isinstance(payload, list):
        return []

    students: list[StudentRecord] = []
    for item in payload:
        if isinstance(item, dict):
            students.append(clone_student(item))

    return students


def load_text_resource(file_path: Path) -> str:
    """Read a text resource from disk with a friendly fallback message."""

    try:
        return file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"Resource not found: {file_path.name}"
    except OSError:
        return f"Could not read resource: {file_path.name}"


# Data lookup helpers:
# These functions answer "who?" and "which batch?" before the analytics layer
# starts calculating anything.


def get_student_by_id(student_id: str, students: list[StudentRecord] | None = None) -> StudentRecord | None:
    """Return one student record by ID, or None if it does not exist."""

    student_lookup = students if students is not None else load_students()
    target_id = student_id.strip().upper()

    for student in student_lookup:
        if str(student.get("student_id", "")).upper() == target_id:
            return clone_student(student)

    return None


def get_students_in_batch(batch: str, students: list[StudentRecord] | None = None) -> list[StudentRecord]:
    """Return all students that belong to the requested batch."""

    student_lookup = students if students is not None else load_students()
    target_batch = normalize_batch(batch)

    return [
        clone_student(student)
        for student in student_lookup
        if normalize_batch(str(student.get("batch", ""))) == target_batch
    ]


# Analytics helpers:
# These functions turn raw student data into teacher-friendly summaries.


def build_risk_reasons(
    student: StudentRecord,
    min_quiz_score: int = 60,
    min_attendance: int = 70,
) -> list[str]:
    """Return the list of risk reasons for a student."""

    reasons: list[str] = []

    if int(student.get("average_quiz_score", 0)) < min_quiz_score:
        reasons.append("Average quiz score is below the target threshold.")

    if int(student.get("attendance_percent", 0)) < min_attendance:
        reasons.append("Attendance is below the expected threshold.")

    if int(student.get("missing_assignments", 0)) > 0:
        reasons.append("The student has missing assignments.")

    return reasons


def risk_level_from_reason_count(reason_count: int) -> str:
    """Convert a number of risk reasons into a labeled risk level."""

    if reason_count >= 3:
        return "High Risk"
    if reason_count == 2:
        return "Medium Risk"
    return "Low Risk"


def build_at_risk_student_entry(
    student: StudentRecord,
    min_quiz_score: int = 60,
    min_attendance: int = 70,
) -> JSONDict | None:
    """Build an at-risk student summary or return None if not at risk."""

    # First decide whether the student has any risk signals at all.
    reasons = build_risk_reasons(
        student,
        min_quiz_score=min_quiz_score,
        min_attendance=min_attendance,
    )

    if not reasons:
        return None

    return {
        "student_id": str(student.get("student_id", "")),
        "name": str(student.get("name", "")),
        "risk_level": risk_level_from_reason_count(len(reasons)),
        "risk_reasons": reasons,
        "attendance_percent": int(student.get("attendance_percent", 0)),
        "average_quiz_score": int(student.get("average_quiz_score", 0)),
        "missing_assignments": int(student.get("missing_assignments", 0)),
        "weak_topics": [str(topic) for topic in student.get("weak_topics", [])],
    }


def find_at_risk_students_for_batch(
    batch: str,
    min_quiz_score: int = 60,
    min_attendance: int = 70,
    students: list[StudentRecord] | None = None,
) -> list[JSONDict]:
    """Return at-risk students for one batch."""

    batch_students = get_students_in_batch(batch, students=students)
    at_risk_students: list[JSONDict] = []

    for student in batch_students:
        risk_entry = build_at_risk_student_entry(
            student,
            min_quiz_score=min_quiz_score,
            min_attendance=min_attendance,
        )
        if risk_entry is not None:
            at_risk_students.append(risk_entry)

    # Sort so the most urgent students appear first in the result.
    return sorted(
        at_risk_students,
        key=lambda item: (
            RISK_PRIORITY[item["risk_level"]],
            item["average_quiz_score"],
            item["attendance_percent"],
            item["name"],
        ),
    )


def aggregate_weak_topics_for_batch(
    batch: str,
    students: list[StudentRecord] | None = None,
) -> dict[str, int]:
    """Count weak topics across all students in a batch."""

    batch_students = get_students_in_batch(batch, students=students)
    topic_counts: dict[str, int] = {}

    for student in batch_students:
        for topic in student.get("weak_topics", []):
            topic_name = str(topic).strip().lower()
            if not topic_name:
                continue
            topic_counts[topic_name] = topic_counts.get(topic_name, 0) + 1

    return dict(sorted(topic_counts.items(), key=lambda item: (-item[1], item[0])))


def build_topic_weakness_report(
    batch: str,
    students: list[StudentRecord] | None = None,
) -> JSONDict:
    """Build a weak-topic summary for a batch."""

    batch_students = get_students_in_batch(batch, students=students)
    # We pass the already filtered students so we do not repeat the batch filter.
    weak_topics = aggregate_weak_topics_for_batch(batch, students=batch_students)

    return {
        "batch": normalize_batch(batch),
        "total_students": len(batch_students),
        "weak_topics": weak_topics,
        "recommended_revision_order": list(weak_topics.keys()),
    }


def get_topic_support_plan(topic: str) -> JSONDict:
    """Return a topic-specific remedial support template."""

    topic_key = topic.strip().lower()
    support = TOPIC_SUPPORT_LIBRARY.get(topic_key)

    # If the topic is not in our library yet, return a generic fallback instead
    # of failing. That keeps the tool useful even for new topics.
    if support is None:
        support = {
            "revision_activity": f"Review the core idea of {topic_key} with one worked example.",
            "practice_task": f"Complete one short coding exercise focused on {topic_key}.",
            "quick_check": f"Ask the student to explain {topic_key} in their own words.",
        }

    return {
        "topic": topic_key,
        "revision_activity": support["revision_activity"],
        "practice_task": support["practice_task"],
        "quick_check": support["quick_check"],
    }


def build_remedial_plan(student_id: str, students: list[StudentRecord] | None = None) -> JSONDict:
    """Generate a simple remedial plan for one student."""

    student = get_student_by_id(student_id, students=students)
    if student is None:
        return {
            "error": "Student not found",
            "student_id": student_id,
        }

    # Build one mini-plan per weak topic so the teacher gets actionable steps.
    topic_plan = [get_topic_support_plan(topic) for topic in student.get("weak_topics", [])]

    if topic_plan:
        plan_summary = (
            f"{student['name']} should revise {len(topic_plan)} topic(s) using short concept review, "
            "guided practice, and a quick verbal check after each activity."
        )
    else:
        plan_summary = (
            f"{student['name']} does not currently have any recorded weak topics. "
            "Continue regular practice and classroom participation."
        )

    return {
        "student_id": student["student_id"],
        "student_name": student["name"],
        "plan_summary": plan_summary,
        "topic_plan": topic_plan,
    }


def build_missing_assignment_report(
    batch: str,
    students: list[StudentRecord] | None = None,
) -> JSONDict:
    """Return all students in a batch who have missing assignments."""

    batch_students = get_students_in_batch(batch, students=students)
    missing_students = [
        {
            "student_id": student["student_id"],
            "name": student["name"],
            "missing_assignments": student["missing_assignments"],
            "attendance_percent": student["attendance_percent"],
            "average_quiz_score": student["average_quiz_score"],
            "weak_topics": student["weak_topics"],
        }
        for student in batch_students
        if int(student.get("missing_assignments", 0)) > 0
    ]

    return {
        "batch": normalize_batch(batch),
        "students_with_missing_assignments": missing_students,
        "total_count": len(missing_students),
    }


def build_revision_topic_recommendation(
    batch: str,
    max_topics: int = 3,
    students: list[StudentRecord] | None = None,
) -> JSONDict:
    """Recommend the most common weak topics for a batch."""

    weak_topics = aggregate_weak_topics_for_batch(batch, students=students)
    # Negative topic counts do not make sense, so clamp the lower bound to zero.
    topic_limit = max(0, max_topics)
    recommended_topics = list(weak_topics.keys())[:topic_limit]

    return {
        "batch": normalize_batch(batch),
        "recommended_topics": recommended_topics,
        "reason": "These topics appear most frequently in student weak topic data.",
    }
