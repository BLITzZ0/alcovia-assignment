def make_tool(name, description, properties, required):
    return {
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False
        }
    }


student_id = {
    "type": "string",
    "description": "Student ID obtained from list_students."
}


TOOLS = [
    make_tool(
        "list_students",
        "List students accessible to the caller. Filter by name if needed. "
        "If multiple students match, ask the user to clarify.",
        {
            "name": {
                "type": "string",
                "description": "Optional full or partial student name."
            }
        },
        []
    ),

    make_tool(
        "get_roadmap",
        "Retrieve a student's goals, milestones, completion status and "
        "due dates. Do not invent missing roadmap information.",
        {
            "student_id": student_id
        },
        ["student_id"]
    ),

    make_tool(
        "list_sessions",
        "Retrieve sessions for an authorized student in chronological "
        "order. Omit status to retrieve all sessions.",
        {
            "student_id": student_id,
            "status": {
                "type": "string",
                "enum": ["upcoming", "past"]
            }
        },
        ["student_id"]
    ),

    make_tool(
        "get_progress",
        "Retrieve student progress entries within an optional inclusive "
        "date range. Omit dates to retrieve all entries.",
        {
            "student_id": student_id,
            "from": {
                "type": "string",
                "format": "date",
                "description": "Start date in YYYY-MM-DD format."
            },
            "to": {
                "type": "string",
                "format": "date",
                "description": "End date in YYYY-MM-DD format."
            }
        },
        ["student_id"]
    ),

    make_tool(
        "search_faqs",
        "Search current programme policies and frequently asked questions. "
        "Only use relevant results. Do not guess when no results match.",
        {
            "query": {
                "type": "string",
                "minLength": 1,
                "description": "Question about the programme or its policies."
            }
        },
        ["query"]
    ),

    make_tool(
        "reschedule_session",
        "Move a scheduled session after the user confirms the session "
        "and new time. Requires 12 hours notice. Refuse scheduling "
        "conflicts, winter break and monthly limit violations.",
        {
            "session_id": {
                "type": "string",
                "description": "Session ID obtained from list_sessions."
            },
            "new_datetime": {
                "type": "string",
                "format": "date-time",
                "description": "ISO 8601 datetime with timezone offset."
            }
        },
        ["session_id", "new_datetime"]
    ),

    make_tool(
        "escalate_to_coach",
        "Create a task for the student's assigned coach when human "
        "assistance is required. Include only relevant facts.",
        {
            "student_id": student_id,
            "reason": {
                "type": "string",
                "minLength": 1,
                "description": "Reason for escalation, such as mentor_change."
            },
            "summary": {
                "type": "string",
                "minLength": 1,
                "description": "Factual summary of the issue."
            }
        },
        ["student_id", "reason", "summary"]
    ),

    make_tool(
        "log_feedback",
        "Record feedback or a complaint for an authorized student. "
        "Preserve the user's intended meaning.",
        {
            "student_id": student_id,
            "text": {
                "type": "string",
                "minLength": 1,
                "description": "Feedback or complaint provided by the user."
            }
        },
        ["student_id", "text"]
    )
]