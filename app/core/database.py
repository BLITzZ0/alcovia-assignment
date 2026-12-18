import json
from pathlib import Path
from copy import deepcopy
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"


def load_json(filename):
    with (DATA_DIR / filename).open(encoding="utf-8") as file:
        return json.load(file)



NOW = datetime.fromisoformat(load_json("meta.json")["now"])

original_data = {
    "students": load_json("students.json"),
    "parents": load_json("parents.json"),
    "coaches": load_json("coaches.json"),
    "roadmaps": load_json("roadmaps.json"),
    "sessions": load_json("sessions.json"),
    "progress_logs": load_json("progress_logs.json"),
    "faqs": load_json("faqs.json")
}


def remove_duplicate_sessions(sessions):
    unique = {}

    for session in sessions:
        session_id = session["session_id"]

        if session_id in unique and unique[session_id] != session:
            raise ValueError(f"Conflicting session: {session_id}")

        unique[session_id] = session

    return list(unique.values())


original_data["sessions"] = remove_duplicate_sessions(
    original_data["sessions"]
)

db = deepcopy(original_data)


ACTION_LOG = ROOT / "actions_log.jsonl"


def reset_data():
    db.clear()
    db.update(deepcopy(original_data))
    ACTION_LOG.write_text("", encoding="utf-8")