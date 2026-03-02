from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

from openpyxl import load_workbook

from generate.task_generator import TaskRow


EXPECTED_HEADERS = [
    "ID",
    "Function",
    "Sub-Function",
    "Project\tDescription",
    "Milestone (Y/N)",
    "Owner",
    "Start Date",
    "End State",
    "Status",
    "Dependencies",
]


HEADER_ALIASES = {
    "Project\tDescription": ["Project Description", "Project\tDescription"],
}


def _normalize(value: str) -> str:
    return " ".join((value or "").strip().split()).lower()


def _build_header_map(header_cells: List[str]) -> Dict[str, int]:
    normalized_cells = [_normalize(h) for h in header_cells]
    result: Dict[str, int] = {}

    for expected in EXPECTED_HEADERS:
        accepted = [expected] + HEADER_ALIASES.get(expected, [])
        accepted_norm = {_normalize(a) for a in accepted}
        idx = next(
            (i for i, h in enumerate(normalized_cells) if h in accepted_norm),
            None,
        )
        if idx is None:
            raise ValueError(f"Missing expected header '{expected}' in template sheet.")
        result[expected] = idx + 1
    return result


def write_workplan(
    template_xlsx: Path,
    output_xlsx: Path,
    main_sheet_name: str,
    tasks: Sequence[TaskRow],
) -> None:
    wb = load_workbook(filename=str(template_xlsx))
    if main_sheet_name not in wb.sheetnames:
        raise ValueError(f"Main sheet '{main_sheet_name}' not found in template workbook.")

    ws = wb[main_sheet_name]
    header_row_index = 1
    header_values = [str(c.value or "") for c in ws[header_row_index]]
    header_map = _build_header_map(header_values)

    row_idx = header_row_index + 1
    for task in tasks:
        ws.cell(row=row_idx, column=header_map["ID"], value=task.task_id)
        ws.cell(row=row_idx, column=header_map["Function"], value=task.function)
        ws.cell(row=row_idx, column=header_map["Sub-Function"], value=task.sub_function)
        ws.cell(
            row=row_idx,
            column=header_map["Project\tDescription"],
            value=task.project_description,
        )
        ws.cell(row=row_idx, column=header_map["Milestone (Y/N)"], value=task.milestone_yn)
        ws.cell(row=row_idx, column=header_map["Owner"], value=task.owner)
        ws.cell(row=row_idx, column=header_map["Start Date"], value=task.start_date)
        ws.cell(row=row_idx, column=header_map["End State"], value=task.end_state)
        ws.cell(row=row_idx, column=header_map["Status"], value=task.status)
        ws.cell(row=row_idx, column=header_map["Dependencies"], value=task.dependencies)
        row_idx += 1

    if "Evidence" in wb.sheetnames:
        del wb["Evidence"]
    ev_sheet = wb.create_sheet("Evidence")
    ev_sheet.append(
        [
            "task_id",
            "source_file",
            "page_or_sheet",
            "excerpt",
            "confidence",
            "retrieval_method",
            "needs_human_review",
        ]
    )
    for task in tasks:
        ev = task.evidence
        ev_sheet.append(
            [
                task.task_id,
                ev.source_file,
                ev.page_or_sheet,
                ev.excerpt,
                ev.confidence,
                ev.retrieval_method,
                task.needs_human_review,
            ]
        )

    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_xlsx))
