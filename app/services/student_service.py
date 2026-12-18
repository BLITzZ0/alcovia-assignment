from app.core.database import db
from app.core.authorization import get_accessible_students


def list_students(caller_id: str, role: str, name: str | None = None):
    allowed_ids = get_accessible_students(caller_id, role)

    results = []

    for student in db["students"]:
        if student["student_id"] not in allowed_ids:
            continue

        if name and name.strip().casefold() not in student["name"].strip().casefold():
            continue

        results.append({
            "student_id": student["student_id"],
            "name": student["name"].strip(),
            "grade": student["grade"],
            "coach_id": student["coach_id"],
            "status": student["status"]
        })

    return {"students": results}