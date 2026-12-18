import re

from app.core.database import db
from app.core.authorization import get_accessible_students
from app.core.exceptions import ToolException


STOP_WORDS = {
    "what", "is", "a", "an", "the", "how", "do",
    "i", "can", "my", "to", "of", "are", "does",
    "for", "in", "your", "me", "we", "you", "it",
    "about", "please", "tell", "with", "and", "or",
    "there", "be", "get", "if", "will", "much",
    "many", "times", "when", "where", "want", "our"
}


SYNONYMS = {
    "sessions": "session",
    "rescheduling": "reschedule",
    "rescheduled": "reschedule",
    "reschedules": "reschedule",
    "move": "reschedule",
    "moving": "reschedule",
    "postpone": "reschedule",
    "refunds": "refund",
    "refundable": "refund",
    "payments": "payment",
    "pay": "payment",
    "paying": "payment",
    "discounts": "discount",
    "siblings": "sibling",
    "mentors": "mentor",
    "coaches": "coach",
    "students": "student",
    "parents": "parent",
    "workshops": "workshop",
    "program": "programme",
    "duration": "long",
    "length": "long",
    "paused": "pause",
    "pausing": "pause",
    "changing": "change",
    "missed": "miss",
    "misses": "miss",
    "missing": "miss",
    "certificates": "certificate",
    "reports": "report",
    "applications": "application",
    "universities": "university",
    "escalations": "escalation",
    "tracked": "track",
    "tracking": "track",
    "privacy": "protected",
    "protection": "protected",
    "holidays": "break",
    "holiday": "break"
}


GENERIC_WORDS = {
    "session", "programme", "student", "mentor",
    "coach", "parent", "policy", "discount"
}


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.casefold())

    return {
        SYNONYMS.get(word, word)
        for word in words
        if word not in STOP_WORDS
    }


def get_latest_faqs(role):
    latest = {}

    for faq in db["faqs"]:
        audience = faq.get("audience")

        if audience == "internal":
            if role != "coach":
                continue
        elif audience != "all":
            continue

        question = " ".join(
            faq["question"].strip().casefold().split()
        )

        if (
            question not in latest
            or faq["updated_at"] > latest[question]["updated_at"]
        ):
            latest[question] = faq

    return list(latest.values())


def calculate_score(query_words, question_words):
    if not query_words or not question_words:
        return 0

    matches = query_words & question_words

    if not matches:
        return 0

    if query_words == question_words:
        return 1.0

    specific_query = query_words - GENERIC_WORDS

    if specific_query and not (specific_query & question_words):
        return 0

    if query_words <= question_words:
        return 0.9 + 0.1 * len(matches) / len(question_words)

    coverage = len(matches) / len(query_words)

    if coverage < 0.5:
        return 0

    similarity = len(matches) / len(query_words | question_words)

    return 0.7 * coverage + 0.3 * similarity


def search_faqs(caller_id, role, query):
    get_accessible_students(caller_id, role)

    if not isinstance(query, str) or not query.strip():
        raise ToolException(
            "invalid_request",
            "Query is required."
        )

    query_words = tokenize(query)

    if not query_words:
        return {"results": []}

    latest_faqs = get_latest_faqs(role)

    results = []

    for faq in latest_faqs:
        question_words = tokenize(faq["question"])

        score = calculate_score(query_words, question_words)

        if score <= 0:
            continue

        results.append((
            score,
            {
                "faq_id": faq["faq_id"],
                "question": faq["question"],
                "answer": faq["answer"],
                "updated_at": faq["updated_at"]
            }
        ))

    results.sort(
        key=lambda item: (
            item[0],
            item[1]["updated_at"]
        ),
        reverse=True
    )

    return {
        "results": [item[1] for item in results]
    }