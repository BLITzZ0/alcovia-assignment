from uuid import uuid4

from app.core.authorization import verify_access
from app.core.exceptions import ToolException
from app.utils.logger import log_action
from app.core.database import db

def log_feedback(caller_id, role, student_id, text):
    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolException("invalid_request", "student_id is required.")

    verify_access(caller_id, role, student_id)

    if not isinstance(text, str) or not text.strip():
        raise ToolException("invalid_request", "Feedback cannot be empty.")

    feedback_id = f"FB-{uuid4().hex}"

    log_action("log_feedback", caller_id, role, {
        "feedback_id": feedback_id,
        "student_id": student_id,
        "text": text.strip()
    })

    return {
        "feedback": {
            "feedback_id": feedback_id,
            "student_id": student_id
        }
    }


def escalate_to_coach(caller_id, role, student_id, reason, summary):
    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolException("invalid_request", "student_id is required.")

    verify_access(caller_id, role, student_id)

    if not isinstance(reason, str) or not reason.strip():
        raise ToolException("invalid_request", "Reason is required.")

    if not isinstance(summary, str) or not summary.strip():
        raise ToolException("invalid_request", "Summary is required.")

    student = next(
        (s for s in db["students"] if s["student_id"] == student_id),
        None
    )

    if not student:
        raise ToolException("not_found", "Student not found.")

    coach_id = student.get("coach_id")

    if not any(
        c["coach_id"] == coach_id and student_id in c["student_ids"]
        for c in db["coaches"]
    ):
        raise ToolException("not_found", "Assigned coach not found.")

    task = {
        "task_id": f"T-{uuid4().hex}",
        "student_id": student_id,
        "coach_id": coach_id,
        "reason": reason.strip()
    }

    log_action("escalate_to_coach", caller_id, role, {
        **task,
        "summary": summary.strip()
    })

    return {"task": task}