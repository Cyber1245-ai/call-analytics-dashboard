"""
stats.py — Compute summary statistics from parsed call records.
"""

from collections import Counter
from datetime import datetime


def compute_summary(records: list[dict]) -> dict:
    """
    Compute summary statistics from a list of call records.

    Args:
        records: List of normalized call record dicts

    Returns:
        dict with summary statistics
    """
    total = len(records)
    if total == 0:
        return {"total_calls": 0}

    status_counts = Counter(r.get("status", "unknown") for r in records)
    answered = status_counts.get("answered", 0)
    no_answer = status_counts.get("no-answer", 0)
    failed = status_counts.get("failed", 0)

    durations = [
        r["duration_seconds"]
        for r in records
        if r.get("duration_seconds") and r["duration_seconds"] > 0
    ]
    avg_duration = int(sum(durations) / len(durations)) if durations else 0

    timestamps = [r["timestamp"] for r in records if r.get("timestamp")]
    peak_hour = _peak_hour(timestamps)

    return {
        "total_calls": total,
        "answered": answered,
        "no_answer": no_answer,
        "failed": failed,
        "answer_rate": round(answered / total * 100, 1) if total else 0,
        "failure_rate": round(failed / total * 100, 1) if total else 0,
        "avg_duration_seconds": avg_duration,
        "avg_duration_formatted": _format_duration(avg_duration),
        "peak_hour": peak_hour,
        "status_breakdown": dict(status_counts),
    }


def calls_by_day(records: list[dict]) -> dict:
    """Return a dict mapping date strings to call counts."""
    counts: dict = {}
    for r in records:
        ts = r.get("timestamp")
        if ts:
            day = ts.strftime("%Y-%m-%d")
            counts[day] = counts.get(day, 0) + 1
    return dict(sorted(counts.items()))


def calls_by_hour(records: list[dict]) -> dict:
    """Return a dict mapping hour (0-23) to call counts."""
    counts: dict = {h: 0 for h in range(24)}
    for r in records:
        ts = r.get("timestamp")
        if ts:
            counts[ts.hour] = counts.get(ts.hour, 0) + 1
    return counts


def _peak_hour(timestamps: list[datetime]) -> str:
    if not timestamps:
        return "N/A"
    hour_counts: dict = {}
    for ts in timestamps:
        hour_counts[ts.hour] = hour_counts.get(ts.hour, 0) + 1
    peak = max(hour_counts, key=hour_counts.get)
    suffix = "AM" if peak < 12 else "PM"
    display = peak if peak <= 12 else peak - 12
    return f"{display}:00 {suffix}"


def _format_duration(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}s"
    m, s = divmod(seconds, 60)
    return f"{m}m {s}s"
