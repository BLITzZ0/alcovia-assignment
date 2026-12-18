from datetime import datetime

from app.core.database import db
from app.core.authorization import verify_access
from app.core.exceptions import ToolException


def parse_date(value):
    if isinstance(value, str):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue

    raise ToolException("invalid_request", "Invalid date format.")


def get_progress(caller_id, role, student_id, start=None, end=None):
    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolException("invalid_request", "student_id is required.")

    verify_access(caller_id, role, student_id)

    start = parse_date(start) if start is not None else None
    end = parse_date(end) if end is not None else None

    if start and end and start > end:
        raise ToolException("invalid_request", "Invalid date range.")

    results = []

    for log in db["progress_logs"]:
        if log["student_id"] != student_id:
            continue

        date = parse_date(log["date"])

        if start and date < start:
            continue

        if end and date > end:
            continue

        results.append({
            "log_id": log["log_id"],
            "student_id": log["student_id"],
            "date": date.isoformat(),
            "text": log["text"]
        })

    results.sort(key=lambda x: x["date"])

    return {"entries": results}