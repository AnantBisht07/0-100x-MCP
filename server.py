"""AI Teacher Assistant MCP server.

This file stays focused on the MCP interface layer.
The plain Python classroom logic lives in teacher_logic.py so beginners can
learn the business rules separately from the MCP decorators.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from teacher_logic import (
    JSONDict,
    RUBRIC_FILE,
    SYLLABUS_FILE,
    build_missing_assignment_report,
    build_remedial_plan,
    build_revision_topic_recommendation,
    build_topic_weakness_report,
    find_at_risk_students_for_batch,
    get_student_by_id,
    load_text_resource,
    normalize_batch,
)

# This object is the MCP server. Everything decorated with @mcp.tool,
# @mcp.resource, or @mcp.prompt gets exposed to an MCP client.
mcp = FastMCP(
    name="AI Teacher Assistant",
    instructions=(
        "A beginner-friendly MCP server for classroom teaching workflows. "
        "Use its tools for student analytics, its resources for class documents, "
        "and its prompts for reusable teaching tasks."
    ),
)

# MCP tools:
# A tool is something the AI can call like a function to do a structured action.
# Notice that each tool stays thin and delegates the real work to helpers in
# teacher_logic.py.


@mcp.tool()
def hello_teacher(name: str) -> str:
    """Simple smoke-test tool to confirm the MCP server is running."""

    return f"Hello {name}, your AI Teacher Assistant MCP server is running."


@mcp.tool()
def get_student_profile(student_id: str) -> JSONDict:
    """Return one student's profile from the local classroom dataset."""

    student = get_student_by_id(student_id)
    if student is None:
        return {
            "error": "Student not found",
            "student_id": student_id,
        }

    return student


@mcp.tool()
def find_at_risk_students(
    batch: str,
    min_quiz_score: int = 60,
    min_attendance: int = 70,
) -> list[JSONDict]:
    """Find students in a batch who may need teaching intervention."""

    return find_at_risk_students_for_batch(
        batch=batch,
        min_quiz_score=min_quiz_score,
        min_attendance=min_attendance,
    )


@mcp.tool()
def get_topic_weakness_report(batch: str) -> JSONDict:
    """Aggregate weak topics across all students in a batch."""

    return build_topic_weakness_report(batch)


@mcp.tool()
def generate_remedial_plan(student_id: str) -> JSONDict:
    """Generate a basic remedial learning plan for one student."""

    return build_remedial_plan(student_id)


@mcp.tool()
def get_missing_assignment_report(batch: str) -> JSONDict:
    """Return students in a batch who still have missing assignments."""

    return build_missing_assignment_report(batch)


@mcp.tool()
def recommend_revision_topics(batch: str, max_topics: int = 3) -> JSONDict:
    """Recommend the top weak topics to revise for a batch."""

    return build_revision_topic_recommendation(batch=batch, max_topics=max_topics)


# MCP resources:
# A resource is read-only context. The AI does not "run" it like a tool; it
# reads it, just like reading a file through a safe MCP interface.


@mcp.resource(
    "syllabus://python-basics",
    name="python_basics_syllabus",
    description="The Python Basics course syllabus used by the class.",
    mime_type="text/markdown",
)
def syllabus_resource() -> str:
    """Expose the classroom syllabus as an MCP resource."""

    return load_text_resource(SYLLABUS_FILE)


@mcp.resource(
    "rubric://python-mini-project",
    name="python_mini_project_rubric",
    description="The mini-project rubric for the Python Basics class.",
    mime_type="text/markdown",
)
def rubric_resource() -> str:
    """Expose the classroom project rubric as an MCP resource."""

    return load_text_resource(RUBRIC_FILE)


# MCP prompts:
# A prompt here is a reusable workflow template. It tells the AI which tools to
# call and how to structure the final answer.


@mcp.prompt(
    name="weekly_teacher_report",
    title="Weekly Teacher Report",
    description="Create a reusable weekly teaching analysis workflow for a batch.",
)
def weekly_teacher_report(batch: str) -> str:
    """Return a reusable prompt template for a weekly batch review."""

    normalized_batch = normalize_batch(batch)
    return f"""
You are preparing a weekly teaching report for {normalized_batch}.

Follow this workflow using the MCP tools available to you:
1. Call `find_at_risk_students` for batch `{normalized_batch}`.
2. Call `get_topic_weakness_report` for batch `{normalized_batch}`.
3. Call `recommend_revision_topics` for batch `{normalized_batch}`.
4. For each high-risk or medium-risk student, call `generate_remedial_plan`.
5. Recommend student-specific interventions in clear teacher-friendly language.

Format the final answer with exactly these sections:
- Class overview
- At-risk students
- Common weak topics
- Teaching plan for next week
- Individual student actions

Keep the report practical, specific, and easy for a teacher to act on in one week.
""".strip()


@mcp.prompt(
    name="student_intervention_plan",
    title="Student Intervention Plan",
    description="Create a reusable intervention workflow for one student.",
)
def student_intervention_plan(student_id: str) -> str:
    """Return a reusable prompt template for one student's intervention plan."""

    clean_id = student_id.strip().upper()
    return f"""
You are preparing a student intervention plan for student `{clean_id}`.

Follow this workflow using the MCP tools available to you:
1. Call `get_student_profile` for student `{clean_id}`.
2. Call `generate_remedial_plan` for student `{clean_id}`.
3. Explain the plan in teacher-friendly language.
4. Suggest the next 3 action items for the teacher.

The final response should be supportive, concrete, and easy to use during class follow-up.
""".strip()


def main() -> None:
    """Run the MCP server over stdio."""

    # stdio means the server talks through standard input/output, which is the
    # normal local development mode for MCP servers.
    mcp.run()


if __name__ == "__main__":
    main()
