# AI Teacher Assistant MCP Server

`teacher-assistant-mcp` is a beginner-friendly Python project for Day 1 of an MCP course. It shows how to build a small local MCP server that exposes:

- Tools for structured classroom actions
- Resources for local teaching documents
- Prompts for reusable teaching workflows

The project is designed as a teaching asset, not just a code sample. It uses fake classroom data and keeps the logic simple enough to explain live in class.

## What this project is

This project is a local MCP server called **AI Teacher Assistant**.

Imagine a teacher using an AI app and asking:

- Which students in `batch-a` are at risk?
- What topic should I revise this week?
- Show me missing assignments.
- Create a remedial plan for one student.

An LLM on its own cannot see your local classroom files. This MCP server gives the AI a standard way to access local data and workflows safely.

## Why MCP is useful here

### LLM alone

An LLM alone can give generic teaching advice, but it cannot automatically read your local `students.json`, syllabus, or rubric.

### RAG

RAG is useful when you want the AI to retrieve documents and answer questions from them. That helps with syllabus and rubric lookups.

### MCP

MCP goes further. It gives AI apps a standard client-server protocol for connecting to real tools, local resources, and repeatable workflows.

In this project:

- Tools answer structured questions from student data.
- Resources expose local files such as the syllabus and rubric.
- Prompts provide reusable teaching workflows.

That is why MCP is a strong fit for a classroom assistant.

## Project architecture

```text
teacher-assistant-mcp/
├── README.md
├── requirements.txt
├── server.py
├── teacher_logic.py
├── data/
│   ├── students.json
│   ├── syllabus.md
│   └── rubric.md
└── tests/
    └── test_teacher_logic.py
```

### File overview

- `server.py`: the MCP interface layer with tools, resources, prompts, and `main()`
- `teacher_logic.py`: the pure classroom logic and data-loading helpers
- `data/students.json`: fake student records for two batches
- `data/syllabus.md`: Python Basics syllabus
- `data/rubric.md`: mini-project rubric
- `tests/test_teacher_logic.py`: unit tests for the pure logic layer in `teacher_logic.py`

## Tools exposed

### `hello_teacher(name: str) -> str`

Simple smoke test. Useful for confirming the server is running.

### `get_student_profile(student_id: str) -> dict`

Returns one student profile from `data/students.json`.

### `find_at_risk_students(batch: str, min_quiz_score: int = 60, min_attendance: int = 70) -> list`

Finds students who meet one or more risk conditions:

- Quiz score below threshold
- Attendance below threshold
- Missing assignments greater than zero

Risk levels:

- High Risk: 3 reasons
- Medium Risk: 2 reasons
- Low Risk: 1 reason

### `get_topic_weakness_report(batch: str) -> dict`

Aggregates weak topics across a batch and suggests a revision order.

### `generate_remedial_plan(student_id: str) -> dict`

Builds a simple topic-wise remedial plan for one student.

### `get_missing_assignment_report(batch: str) -> dict`

Lists students in a batch who still have missing assignments.

### `recommend_revision_topics(batch: str, max_topics: int = 3) -> dict`

Returns the top weak topics for a batch based on frequency.

## Resources exposed

### `syllabus://python-basics`

Returns the content of `data/syllabus.md`.

### `rubric://python-mini-project`

Returns the content of `data/rubric.md`.

## Prompts exposed

### `weekly_teacher_report(batch: str) -> str`

A reusable workflow prompt that tells the AI assistant to:

1. Find at-risk students
2. Identify common weak topics
3. Suggest revision topics
4. Recommend student-specific interventions
5. Format the result into a teacher-friendly weekly report

### `student_intervention_plan(student_id: str) -> str`

A reusable workflow prompt that tells the AI assistant to:

1. Get the student profile
2. Generate a remedial plan
3. Explain it in teacher-friendly language
4. Suggest the next 3 action items

## Setup instructions

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Mac/Linux
.venv\Scripts\activate     # Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run instructions

Run the server directly:

```bash
python server.py
```

This uses FastMCP with the default `stdio` transport, which is perfect for local development and for launching the server from MCP Inspector.

Run tests:

```bash
pytest -q
```

## Test with MCP Inspector

The easiest cross-platform command for this project is:

```bash
npx @modelcontextprotocol/inspector python server.py
```

That command starts MCP Inspector and launches your Python server as the connected MCP process.

### Alternative dev command

If your environment has the MCP CLI available, you can also use:

```bash
mcp dev server.py
```

In many official examples you will also see:

```bash
uv run mcp dev server.py
```

That is a current SDK-friendly development flow, but the `npx` Inspector command above remains a great beginner option and should still be shown in class.

## Example prompts to try

Try these in MCP Inspector after connecting:

- Call `hello_teacher` for `"Rohit"`.
- Get the profile of student `S002`.
- Find at-risk students in `batch-a`.
- Ask which topic should be revised this week for `batch-a`.
- Create a remedial plan for student `S002`.
- Show the missing assignment report for `batch-a`.
- Recommend the top 3 revision topics for `batch-a`.
- Use `weekly_teacher_report` for `batch-a`.
- Use `student_intervention_plan` for `S002`.

### Example tool arguments

```json
{
  "name": "Rohit"
}
```

```json
{
  "student_id": "S002"
}
```

```json
{
  "batch": "batch-a"
}
```

```json
{
  "batch": "batch-a",
  "max_topics": 3
}
```

## Teaching notes for Day 1

This project works well for introducing the core MCP idea in a concrete way.

### Suggested classroom flow

1. Start with `hello_teacher` to prove the server is alive.
2. Show `get_student_profile` to explain tool inputs and structured outputs.
3. Show `syllabus://python-basics` to explain resources.
4. Show `weekly_teacher_report` to explain prompts as reusable workflows.
5. Open `server.py` to show the MCP layer, then open `teacher_logic.py` to show the plain Python logic behind it.
6. Run one or two real examples in Inspector so students see the full loop.

### Core teaching message

Students should leave Day 1 understanding this:

- A tool lets the AI do something structured.
- A resource lets the AI read useful context.
- A prompt gives the AI a reusable workflow pattern.
- MCP is the bridge that connects AI apps to all three through a standard protocol.

### Good discussion prompt for class

Ask:

> "What can this AI assistant do now that a plain chatbot could not do by itself?"

That question usually helps learners understand the difference between generic AI behavior and connected AI systems.

## Notes

- All data in this project is fake.
- No external APIs are used.
- No database is required.
- No secrets are needed.
- The logic is intentionally deterministic so it is easy to test and explain.
