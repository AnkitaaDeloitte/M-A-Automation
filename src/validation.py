from __future__ import annotations

from typing import List, Sequence, Tuple

from generate.task_generator import TaskRow


def validate_accuracy_gates(tasks: Sequence[TaskRow]) -> Tuple[bool, List[str]]:
    errors: List[str] = []

    for task in tasks:
        ev = task.evidence
        missing_evidence = any(
            val in {"", "UNKNOWN"}
            for val in [ev.source_file.strip(), ev.page_or_sheet.strip(), ev.excerpt.strip()]
        )
        if missing_evidence and not task.needs_human_review:
            errors.append(
                f"{task.task_id}: Missing evidence fields but needs_human_review is not TRUE."
            )

        # Hard rule: do not invent owner/date/dependencies unless text support exists.
        # This implementation keeps these UNKNOWN by default.
        if task.owner != "UNKNOWN":
            errors.append(f"{task.task_id}: Owner is populated; requires explicit evidence workflow.")
        if task.start_date != "UNKNOWN":
            errors.append(f"{task.task_id}: Start Date is populated; requires explicit evidence workflow.")
        if task.dependencies != "UNKNOWN":
            errors.append(
                f"{task.task_id}: Dependencies are populated; requires explicit evidence workflow."
            )

    return (len(errors) == 0, errors)
