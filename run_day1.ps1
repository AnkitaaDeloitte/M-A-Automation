param(
  [Parameter(Mandatory=$true)][string]$BasePath,
  [string]$FunctionName = "Facilities",
  [string]$TemplateFileName = "Day 1 Workplan Template.xlsx",
  [switch]$EnableOCR
)

$TemplatePath = Join-Path (Join-Path $BasePath "Template") $TemplateFileName

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$outDir = Join-Path (Join-Path $BasePath "Outputs") $FunctionName
$outputXlsx = Join-Path $outDir ("Day1Workplan_Populated_{0}.xlsx" -f $ts)
$outputJson = Join-Path $outDir ("Day1Workplan_Output_{0}.json" -f $ts)

$ocrArg = ""
if ($EnableOCR) { $ocrArg = "--enable-ocr" }

python src/main.py `
  --base-path "$BasePath" `
  --function-name "$FunctionName" `
  --template-xlsx "$TemplatePath" `
  --output-xlsx "$outputXlsx" `
  --output-json "$outputJson" `
  --main-sheet-name "Facilities" `
  $ocrArg
