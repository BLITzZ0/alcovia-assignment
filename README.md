# Alcovia Assistant Tools

A FastAPI backend providing eight tools for an AI assistant serving
students, parents and coaches.

## Tech Stack

- Python 3.11
- FastAPI
- Pydantic
- Pytest
- JSON-based in-memory storage

## Installation

Create and activate a Python virtual environment, then install dependencies.

```bash
pip install -r requirements.txt
```

## Start the Service

```bash
python -m uvicorn app.main:app
```

- Base URL: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## Run Tests

```bash
python -m pytest -q
```

The test suite contains 64 tests covering official sample calls,
authorization, privacy, data inconsistencies, scheduling conflicts,
input validation and state restoration.

## API Endpoints

| Method | Endpoint |
|--------|----------|
| GET | /tools |
| POST | /tools/list_students |
| POST | /tools/get_roadmap |
| POST | /tools/list_sessions |
| POST | /tools/get_progress |
| POST | /tools/search_faqs |
| POST | /tools/reschedule_session |
| POST | /tools/escalate_to_coach |
| POST | /tools/log_feedback |
| POST | /reset |

## Data Findings and Design Decisions

- Session S057 appeared twice. Identical duplicates are removed during loading.
- Progress logs contain ISO and DD/MM/YYYY dates. Both are normalized to ISO format.
- Session timestamps contain UTC and IST offsets. Comparisons use timezone-aware datetimes.
- Some past sessions remain marked as scheduled. Upcoming sessions must satisfy both time and status conditions.
- Conflicting FAQ versions are resolved using the latest updated_at value.
- Student ST015 has no roadmap or progress entries. Missing roadmaps return not_found, while empty progress returns an empty list.
- Similar student names are handled through case-insensitive matching without automatically selecting a student.
- Internal session notes contain confidential information and embedded instructions. Only family-safe summaries are returned.
- Roadmap and progress records are returned independently to preserve conflicting source information.

## Privacy and Business Rules

- Teens access their own records, parents access linked children, and coaches access assigned students.
- Caller identity is assumed to be authenticated by the upstream application.
- Internal FAQs are restricted to coaches.
- Application time comes exclusively from meta.json.
- Rescheduling requires 12 hours' notice before the original session and permits three successful changes per student per calendar month.
- Scheduling conflicts, inactive students and winter-break bookings are rejected.

## Storage and Assumptions

The original JSON files remain unchanged. Runtime modifications are
maintained in memory, and successful actions are appended to
actions_log.jsonl.

POST /reset restores the original dataset and clears the action log.
The service is designed for single-worker execution. Restarting the
server restores the original in-memory state.