from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from generate.task_generator import generate_day1_tasks, tasks_to_json_dict
from ingest.extractors import collect_inputs, extract_text_chunks
from validation import validate_accuracy_gates
from write.xlsx_writer import write_workplan


def _default_output_path(base: Path, function_name: str, prefix: str, suffix: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return base / "Outputs" / function_name / f"{prefix}_{ts}.{suffix}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Day 1 Workplan Agent")
    parser.add_argument("--base-path", required=True, help="Base deal folder path")
    parser.add_argument("--function-name", required=True, help="Business function name, e.g., Facilities")
    parser.add_argument("--template-xlsx", required=True, help="Path to Day 1 template workbook")
    parser.add_argument("--output-xlsx", default=None, help="Output populated workbook path")
    parser.add_argument("--output-json", default=None, help="Output JSON path")
    parser.add_argument("--enable-ocr", action="store_true", help="Enable OCR for scanned PDFs")
    parser.add_argument(
        "--main-sheet-name",
        default="Facilities",
        help="Main workplan sheet name in template",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    base_path = Path(args.base_path)
    function_name = args.function_name
    template_xlsx = Path(args.template_xlsx)

    output_xlsx = (
        Path(args.output_xlsx)
        if args.output_xlsx
        else _default_output_path(base_path, function_name, "Day1Workplan_Populated", "xlsx")
    )
    output_json = (
        Path(args.output_json)
        if args.output_json
        else _default_output_path(base_path, function_name, "Day1Workplan_Output", "json")
    )

    files = collect_inputs(base_path=base_path, function_name=function_name)
    all_chunks = []
    for file_path in files:
        all_chunks.extend(extract_text_chunks(file_path, enable_ocr=args.enable_ocr))

    tasks = generate_day1_tasks(function_name=function_name, chunks=all_chunks)

    is_valid, errors = validate_accuracy_gates(tasks)
    if not is_valid:
        print("Validation warnings/errors:")
        for err in errors:
            print(f"- {err}")

    write_workplan(
        template_xlsx=template_xlsx,
        output_xlsx=output_xlsx,
        main_sheet_name=args.main_sheet_name,
        tasks=tasks,
    )

    payload = {
        "meta": {
            "base_path": str(base_path),
            "function_name": function_name,
            "input_files": [str(p) for p in files],
            "main_sheet_name": args.main_sheet_name,
        },
        "validation": {"passed": is_valid, "errors": errors},
        "tasks": tasks_to_json_dict(tasks),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote Excel: {output_xlsx}")
    print(f"Wrote JSON : {output_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
