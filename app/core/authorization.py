from app.core.database import db
from app.core.exceptions import ToolException


def get_accessible_students(caller_id: str, role: str):

    if role == "teen":
        for student in db["students"]:
            if student["student_id"] == caller_id:
                return [caller_id]

    elif role == "parent":
        for parent in db["parents"]:
            if parent["parent_id"] == caller_id:
                return parent["student_ids"].copy()

    elif role == "coach":
        for coach in db["coaches"]:
            if coach["coach_id"] == caller_id:
                return coach["student_ids"].copy()

    raise ToolException("forbidden", "Invalid caller or role.")

def verify_access(caller_id: str, role: str, student_id: str):
    allowed_students = get_accessible_students(caller_id, role)

    if student_id not in allowed_students:
        raise ToolException(
            "forbidden",
            "You cannot access this student's data."
        )