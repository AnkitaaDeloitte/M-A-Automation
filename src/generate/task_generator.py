from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Sequence

from ingest.extractors import TextChunk


@dataclass
class Evidence:
    source_file: str
    page_or_sheet: str
    excerpt: str
    confidence: float
    retrieval_method: str


@dataclass
class TaskRow:
    task_id: str
    function: str
    sub_function: str
    project_description: str
    milestone_yn: str
    owner: str
    start_date: str
    end_state: str
    status: str
    dependencies: str
    needs_human_review: bool
    evidence: Evidence


# Baseline Day 1 facilities checklist. Keep conservative and evidence-driven.
FACILITIES_CHECKLIST: Sequence[Dict[str, str]] = [
    {
        "task_id": "FAC-001",
        "sub_function": "Site Access",
        "project_description": "Confirm Day 1 badge/access card activation process for all in-scope sites.",
        "end_state": "Access activation process validated and communicated.",
        "keywords": "badge access card site entry security desk",
    },
    {
        "task_id": "FAC-002",
        "sub_function": "Lease & Occupancy",
        "project_description": "Validate lease obligations, landlord notifications, and occupancy constraints impacting Day 1.",
        "end_state": "Lease and occupancy Day 1 constraints documented.",
        "keywords": "lease landlord occupancy premises notification",
    },
    {
        "task_id": "FAC-003",
        "sub_function": "Critical Services",
        "project_description": "Confirm continuity plan for critical site services (power/HVAC/maintenance).",
        "end_state": "Critical service continuity controls identified for Day 1.",
        "keywords": "power hvac maintenance utilities generator critical service",
    },
    {
        "task_id": "FAC-004",
        "sub_function": "Health & Safety",
        "project_description": "Verify emergency response, safety contacts, and incident escalation paths.",
        "end_state": "Safety and escalation contacts validated for go-live.",
        "keywords": "safety emergency evacuation incident escalation",
    },
    {
        "task_id": "FAC-005",
        "sub_function": "Vendor Management",
        "project_description": "Identify key facilities vendors and Day 1 cutover responsibilities.",
        "end_state": "Vendor responsibilities and handoffs confirmed.",
        "keywords": "vendor contractor fm provider sla cutover",
    },
]


def _find_best_evidence(chunks: Sequence[TextChunk], keyword_blob: str) -> Optional[Evidence]:
    keywords = [k for k in keyword_blob.lower().split() if k]
    best_chunk: Optional[TextChunk] = None
    best_score = 0

    for chunk in chunks:
        hay = chunk.text.lower()
        score = sum(1 for kw in keywords if kw in hay)
        if score > best_score:
            best_score = score
            best_chunk = chunk

    if not best_chunk or best_score == 0:
        return None

    excerpt = best_chunk.text.strip().replace("\n", " ")
    excerpt = excerpt[:350] + ("..." if len(excerpt) > 350 else "")
    confidence = min(0.99, 0.5 + (best_score / max(1, len(keywords))) * 0.5)
    return Evidence(
        source_file=best_chunk.source_file,
        page_or_sheet=best_chunk.page_or_sheet,
        excerpt=excerpt,
        confidence=round(confidence, 2),
        retrieval_method=f"keyword_match:{best_chunk.extraction_method}",
    )


def generate_day1_tasks(function_name: str, chunks: Sequence[TextChunk]) -> List[TaskRow]:
    rows: List[TaskRow] = []
    for spec in FACILITIES_CHECKLIST:
        ev = _find_best_evidence(chunks, spec["keywords"])
        rows.append(
            TaskRow(
                task_id=spec["task_id"],
                function=function_name,
                sub_function=spec["sub_function"],
                project_description=spec["project_description"],
                milestone_yn="N",
                owner="UNKNOWN",
                start_date="UNKNOWN",
                end_state=spec["end_state"],
                status="Not Started",
                dependencies="UNKNOWN",
                needs_human_review=ev is None,
                evidence=ev
                if ev
                else Evidence(
                    source_file="UNKNOWN",
                    page_or_sheet="UNKNOWN",
                    excerpt="No direct supporting excerpt found in input corpus.",
                    confidence=0.0,
                    retrieval_method="none",
                ),
            )
        )
    return rows


def tasks_to_json_dict(tasks: Sequence[TaskRow]) -> List[Dict]:
    output: List[Dict] = []
    for task in tasks:
        task_dict = asdict(task)
        output.append(task_dict)
    return output
