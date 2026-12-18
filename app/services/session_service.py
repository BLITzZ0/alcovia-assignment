import re
from datetime import datetime, timedelta
from threading import Lock

from app.utils.logger import log_action
from app.core.database import db, NOW
from app.core.authorization import verify_access
from app.core.exceptions import ToolException


def parse_datetime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def list_sessions(caller_id, role, student_id, status=None):
    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolException("invalid_request", "student_id is required.")

    verify_access(caller_id, role, student_id)

    if status not in (None, "upcoming", "past"):
        raise ToolException("invalid_request", "Invalid session status.")

    results = []

    for session in db["sessions"]:
        if session["student_id"] != student_id:
            continue

        start = parse_datetime(session["start"])

        if status == "upcoming":
            if start <= NOW or session["status"] != "scheduled":
                continue

        if status == "past":
            if start >= NOW or session["status"] == "cancelled":
                continue

        results.append({
            "session_id": session["session_id"],
            "student_id": session["student_id"],
            "type": session["type"],
            "mentor_name": session["mentor_name"],
            "start": session["start"],
            "duration_min": session["duration_min"],
            "status": session["status"],
            "summary": session["summary_for_family"] or None
        })

    results.sort(key=lambda x: parse_datetime(x["start"]))

    return {"sessions": results}


reschedule_lock = Lock()


def reschedule_session(caller_id, role, session_id, new_datetime):
    if not isinstance(session_id, str) or not session_id.strip():
        raise ToolException("invalid_request", "Session ID is required.")

    if not isinstance(new_datetime, str) or not new_datetime.strip():
        raise ToolException("invalid_request", "New datetime is required.")

    with reschedule_lock:
        session = next(
            (s for s in db["sessions"] if s["session_id"] == session_id),
            None
        )

        if not session:
            raise ToolException("not_found", "Session not found.")

        student_id = session["student_id"]

        verify_access(caller_id, role, student_id)

        student = next(
            s for s in db["students"]
            if s["student_id"] == student_id
        )

        if student["status"] != "active":
            raise ToolException("forbidden", "Student is not active.")

        if session["status"] != "scheduled":
            raise ToolException(
                "invalid_request",
                "Session cannot be moved."
            )

        old_start = parse_datetime(session["start"])

        if old_start - NOW < timedelta(hours=12):
            raise ToolException(
                "invalid_request",
                "12 hours notice required."
            )

        pattern = (
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}"
            r"(?::[0-9]{2}(?:\.[0-9]+)?)?"
            r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
        )

        if not re.fullmatch(pattern, new_datetime):
            raise ToolException(
                "invalid_request",
                "Use ISO date and time with a timezone."
            )

        try:
            new_start = parse_datetime(new_datetime)

            if new_start.tzinfo is None:
                raise ValueError

            new_start = new_start.astimezone(NOW.tzinfo)

            new_end = new_start + timedelta(
                minutes=session["duration_min"]
            )

        except (ValueError, OverflowError):
            raise ToolException(
                "invalid_request",
                "Provide a valid datetime with timezone."
            )

        if new_start <= NOW:
            raise ToolException(
                "invalid_request",
                "Time must be in the future."
            )

        if new_start == old_start:
            raise ToolException(
                "invalid_request",
                "Session time is unchanged."
            )

        # Check whether any part of the session overlaps winter break.
        last = new_end - timedelta(microseconds=1)

        for moment in (new_start, last):
            if (
                (moment.month, moment.day) >= (12, 30)
                or (moment.month, moment.day) <= (1, 3)
            ):
                raise ToolException(
                    "invalid_request",
                    "Session overlaps winter break."
                )

        for other in db["sessions"]:
            if other["session_id"] == session_id:
                continue

            if other["status"] != "scheduled":
                continue

            if (
                other["student_id"] != student_id
                and other["mentor_id"] != session["mentor_id"]
            ):
                continue

            other_start = parse_datetime(other["start"])

            other_end = other_start + timedelta(
                minutes=other["duration_min"]
            )

            if new_start < other_end and new_end > other_start:
                raise ToolException(
                    "invalid_request",
                    "Student or mentor has a scheduling conflict."
                )

        counts = db.setdefault("reschedule_counts", {})
        key = (student_id, NOW.year, NOW.month)

        if counts.get(key, 0) >= 3:
            raise ToolException(
                "invalid_request",
                "Monthly rescheduling limit reached."
            )

        log_action("reschedule_session", caller_id, role, {
            "session_id": session_id,
            "student_id": student_id,
            "old_datetime": session["start"],
            "new_datetime": new_start.isoformat()
        })

        session["start"] = new_start.isoformat()
        counts[key] = counts.get(key, 0) + 1

        return {
            "session": {
                "session_id": session_id,
                "student_id": student_id,
                "type": session["type"],
                "mentor_name": session["mentor_name"],
                "start": session["start"],
                "duration_min": session["duration_min"],
                "status": session["status"],
                "summary": session["summary_for_family"] or None
            }
        }