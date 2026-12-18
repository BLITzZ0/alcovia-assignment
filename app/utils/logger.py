import json
from threading import Lock
from uuid import uuid4

from app.core.database import ACTION_LOG, NOW


log_lock = Lock()


def log_action(action, caller_id, role, details):
    entry = {
        "action_id": str(uuid4()),
        "timestamp": NOW.isoformat(),
        "action": action,
        "caller_id": caller_id,
        "role": role,
        "details": details
    }

    with log_lock:
        with ACTION_LOG.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")