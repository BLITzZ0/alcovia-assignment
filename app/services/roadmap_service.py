from app.core.database import db
from app.core.authorization import verify_access
from app.core.exceptions import ToolException


def get_roadmap(caller_id: str, role: str, student_id: str):
    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolException("invalid_request", "student_id is required.")

    verify_access(caller_id, role, student_id)

    for roadmap in db["roadmaps"]:
        if roadmap["student_id"] == student_id:
            return roadmap

    raise ToolException("not_found", "Roadmap not found.")