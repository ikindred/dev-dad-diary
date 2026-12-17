"""Shared test fixture: a pinned copy of the schedule rules.

The tests must not read the live schedule.json. Retuning a slot there would otherwise fail the self-check that
every workflow runs first, and poll.yml would stop handling approvals until the tests were edited.
"""
import json
import tempfile
from pathlib import Path

RULES = {
    "timezone": "Asia/Manila",
    "slots": {"facebook": "08:00", "instagram": "12:00", "tiktok": "20:00", "youtube": "18:00"},
    "max_per_platform_per_day": 1,
    "skip_weekends": True,
}

_folder = tempfile.TemporaryDirectory()  # lives as long as the test process


def rules_file():
    """Path of a schedule.json holding RULES."""
    path = Path(_folder.name) / "schedule.json"
    path.write_text(json.dumps(RULES))
    return path
