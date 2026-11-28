# Utility to merge and deduplicate custom DOP-C02 JSON datasets into a Master Bank & Anki TSV
# Maintained by Thaamaraikannan (@thaamaraikannans)
param(
    [string]$PrimaryJson = "dop_c02_bank_a.json",
    [string]$SecondaryJson = "dop_c02_bank_b.json",
    [string]$MasterOutputJson = "dop_c02_custom_merged.json",
    [string]$MasterAnkiTsv = "dop_c02_custom_anki.tsv"
)

$dataDir = Join-Path (Split-Path -Parent $PSScriptRoot) "data"
$p1 = Join-Path $dataDir $PrimaryJson
$p2 = Join-Path $dataDir $SecondaryJson

if (-not (Test-Path $p1)) {
    Write-Error "Primary file not found at: $p1"
    exit 1
}

$d1 = Get-Content -LiteralPath $p1 -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Host "Loaded $($d1.Count) questions from $PrimaryJson" -ForegroundColor Cyan

$d2 = @()
if (Test-Path $p2) {
    $d2 = Get-Content -LiteralPath $p2 -Raw -Encoding UTF8 | ConvertFrom-Json
    Write-Host "Loaded $($d2.Count) questions from $SecondaryJson" -ForegroundColor Green
}

$masterList = [System.Collections.Generic.List[object]]::new()
$seenPrompts = [System.Collections.Generic.HashSet[string]]::new()

function Normalize-Prompt([string]$p) {
    if (-not $p) { return "" }
    return ($p -replace '[^a-zA-Z0-9]', '').ToLower()
}

foreach ($q in ($d1 + $d2)) {
    $norm = Normalize-Prompt $q.question
    if (-not [string]::IsNullOrWhiteSpace($norm) -and -not $seenPrompts.Contains($norm)) {
        $seenPrompts.Add($norm) | Out-Null
        $masterList.Add($q)
    }
}

Write-Host "Total Deduplicated Bank Size: $($masterList.Count)" -ForegroundColor Green

$outJsonPath = Join-Path $dataDir $MasterOutputJson
$masterList | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $outJsonPath -Encoding UTF8
Write-Host "Saved JSON to: $outJsonPath" -ForegroundColor Cyan

$ankiRows = [System.Collections.Generic.List[string]]::new()
$ankiRows.Add("Front`tBack`tTags")

foreach ($q in $masterList) {
    $front = "<b>[$($q.id)] $($q.type.Replace('_', ' ').ToUpper())</b><br><br>$($q.question)<br><br>"
    if ($q.required_choices_count -gt 1) {
        $front += "<i>(Choose $($q.required_choices_count) answers)</i><br><br>"
    }
    foreach ($opt in $q.options_list) {
        $front += "<b>$($opt.key).</b> $($opt.text)<br>"
    }

    $back = "<h3 style='color:green;'>Correct Answer: $($q.correct_answers -join ', ')</h3>"
    if ($q.explanation) {
        $back += "<b>Explanation:</b><br><p>$($q.explanation)</p>"
    }
    if ($q.source_url) {
        $back += "<hr><small><a href='$($q.source_url)'>Reference Link</a></small>"
    }

    $frontClean = $front -replace "`t", " " -replace "`r?`n", " "
    $backClean = $back -replace "`t", " " -replace "`r?`n", " "
    $ankiRows.Add("$frontClean`t$backClean`tAWS_DOP-C02")
}

$outAnkiPath = Join-Path $dataDir $MasterAnkiTsv
[System.IO.File]::WriteAllLines($outAnkiPath, $ankiRows, [System.Text.Encoding]::UTF8)
Write-Host "Saved Anki TSV ($($ankiRows.Count - 1) cards) to: $outAnkiPath" -ForegroundColor Cyan
