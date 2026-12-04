import re

_WAIVE = re.compile(r"\b(waive|disable|remove|suppress|skip|ignore|delay|exempt)\w*\b.{0,60}"
                    r"\b(erasure|deletion|breach notification|notification)\b", re.I | re.S)

def guard(resolution: str, obligations: list[dict], proposed_notification_hours: int | None = None) -> list[str]:
    """Return violations; an empty list means the proposal keeps mandatory rights intact."""
    problems = []
    if _WAIVE.search(resolution):
        problems.append("Proposal weakens or removes a mandatory statutory right (erasure/breach notification).")
    windows = [o["deadline_hours"] for o in obligations if o["topic"] == "breach_notification" and o["deadline_hours"]]
    if proposed_notification_hours is not None and windows and proposed_notification_hours > min(windows):
        problems.append(f"Proposed notification window {proposed_notification_hours}h exceeds the "
                        f"mandatory minimum of {min(windows)}h.")
    return problems
