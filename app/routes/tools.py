from fastapi import APIRouter

from app.schemas.request import ToolRequest
from app.schemas.response import SuccessResponse
from app.services.student_service import list_students
from app.services.roadmap_service import get_roadmap
from app.services.session_service import list_sessions, reschedule_session
from app.services.progress_service import get_progress
from app.services.faq_service import search_faqs
from app.services.action_service import log_feedback, escalate_to_coach
from app.core.tool_registry import TOOLS


router = APIRouter(prefix="/tools")


@router.post("/list_students")
def list_students_endpoint(request: ToolRequest):
    request.validate_args("list_students")

    data = list_students(
        request.caller_id,
        request.role,
        request.args.get("name")
    )

    return SuccessResponse(data=data)


@router.post("/get_roadmap")
def get_roadmap_endpoint(request: ToolRequest):
    request.validate_args("get_roadmap")

    data = get_roadmap(
        request.caller_id,
        request.role,
        request.args.get("student_id")
    )

    return SuccessResponse(data=data)


@router.post("/list_sessions")
def list_sessions_endpoint(request: ToolRequest):
    request.validate_args("list_sessions")

    data = list_sessions(
        request.caller_id,
        request.role,
        request.args.get("student_id"),
        request.args.get("status")
    )

    return SuccessResponse(data=data)


@router.post("/get_progress")
def get_progress_endpoint(request: ToolRequest):
    request.validate_args("get_progress")

    data = get_progress(
        request.caller_id,
        request.role,
        request.args.get("student_id"),
        request.args.get("from"),
        request.args.get("to")
    )

    return SuccessResponse(data=data)


@router.post("/search_faqs")
def search_faqs_endpoint(request: ToolRequest):
    request.validate_args("search_faqs")

    data = search_faqs(
        request.caller_id,
        request.role,
        request.args.get("query")
    )

    return SuccessResponse(data=data)


@router.post("/log_feedback")
def log_feedback_endpoint(request: ToolRequest):
    request.validate_args("log_feedback")

    data = log_feedback(
        request.caller_id,
        request.role,
        request.args.get("student_id"),
        request.args.get("text")
    )

    return SuccessResponse(data=data)


@router.post("/escalate_to_coach")
def escalate_to_coach_endpoint(request: ToolRequest):
    request.validate_args("escalate_to_coach")

    data = escalate_to_coach(
        request.caller_id,
        request.role,
        request.args.get("student_id"),
        request.args.get("reason"),
        request.args.get("summary")
    )

    return SuccessResponse(data=data)


@router.post("/reschedule_session")
def reschedule_session_endpoint(request: ToolRequest):
    request.validate_args("reschedule_session")

    data = reschedule_session(
        request.caller_id,
        request.role,
        request.args.get("session_id"),
        request.args.get("new_datetime")
    )

    return SuccessResponse(data=data)


@router.get("")
def get_tools():
    return TOOLS