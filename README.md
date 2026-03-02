# Day 1 Workplan Agent

Python 3.10+ CLI to read Facilities deal inputs and generate:
- Populated Day 1 workplan Excel based on a template.
- JSON output containing structured tasks and evidence.

## Folder assumptions
Base path contains:
- `Outputs\Facilities\`
- `Profiles\Buyer\` (buyer profile `.docx`)
- `Profiles\Seller\` (seller profile `.docx`)
- `Runbook\Charter\` (optional guidance docs)
- `Template\` (contains `Day 1 Workplan Template.xlsx`)
- `VDR\Facilities\Buyer\`
- `VDR\Facilities\Seller\`

## Install
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## CLI usage
```bash
python src/main.py \
  --base-path "C:\\Users\\ankitbhatt\\OneDrive - Deloitte (O365D)\\Desktop\\AI Automation" \
  --function-name "Facilities" \
  --template-xlsx "C:\\Users\\ankitbhatt\\OneDrive - Deloitte (O365D)\\Desktop\\AI Automation\\Template\\Day 1 Workplan Template.xlsx" \
  --output-xlsx "C:\\Users\\ankitbhatt\\OneDrive - Deloitte (O365D)\\Desktop\\AI Automation\\Outputs\\Facilities\\Day1Workplan_Populated_20260101_120000.xlsx" \
  --output-json "C:\\Users\\ankitbhatt\\OneDrive - Deloitte (O365D)\\Desktop\\AI Automation\\Outputs\\Facilities\\Day1Workplan_Output_20260101_120000.json" \
  --main-sheet-name "Facilities" \
  --enable-ocr
```

`--enable-ocr` is optional and only needed for scanned PDFs.

If output paths are omitted, timestamped files are auto-created in `Outputs/<function-name>/`.

## PowerShell wrapper
```powershell
./run_day1.ps1 -BasePath "C:\Users\ankitbhatt\OneDrive - Deloitte (O365D)\Desktop\AI Automation" -FunctionName "Facilities" -EnableOCR
```

## Accuracy behavior
- Every task has an evidence record (`source_file`, `page_or_sheet`, `excerpt`, `confidence`, `retrieval_method`).
- If evidence is not found, row is still created with `UNKNOWN` placeholders and `needs_human_review=true`.
- Owner, start date, and dependencies default to `UNKNOWN` to avoid unsupported assumptions.

## Excel behavior
- Uses `openpyxl` to preserve workbook formatting.
- Writes tasks on main sheet (`Facilities`) using header matching.
- Creates/overwrites `Evidence` sheet with evidence rows.

## Expected main sheet headers
- `ID`
- `Function`
- `Sub-Function`
- `Project\tDescription` (or `Project Description` alias)
- `Milestone (Y/N)`
- `Owner`
- `Start Date`
- `End State`
- `Status`
- `Dependencies`
