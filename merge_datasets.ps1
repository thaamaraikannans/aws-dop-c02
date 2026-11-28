# Utility to merge ExamTopics and Tutorials Dojo question datasets into a Master Bank
param(
    [string]$ExamTopicsJson = "DOP-C02 questions.json",
    [string]$TutorialsDojoPattern = "*tutorialsdojo*.json",
    [string]$MasterOutputJson = "DOP-C02_master_question_bank.json",
    [string]$MasterAnkiTsv = "DOP-C02_master_anki_deck.tsv"
)

$scriptDir = $PSScriptRoot
$etPath = Join-Path $scriptDir $ExamTopicsJson

if (-not (Test-Path $etPath)) {
    Write-Error "ExamTopics file not found at: $etPath"
    exit 1
}

$etData = Get-Content -LiteralPath $etPath -Raw | ConvertFrom-Json
Write-Host "Loaded $($etData.Count) questions from ExamTopics ($ExamTopicsJson)" -ForegroundColor Cyan

# Find any Tutorials Dojo JSON files in folder
$tdFiles = Get-ChildItem -Path $scriptDir -Filter $TutorialsDojoPattern -File
$tdData = @()

foreach ($f in $tdFiles) {
    try {
        $loaded = Get-Content -LiteralPath $f.FullName -Raw | ConvertFrom-Json
        $tdData += $loaded
        Write-Host "Loaded $($loaded.Count) questions from: $($f.Name)" -ForegroundColor Green
    } catch {
        Write-Warning "Could not parse $($f.Name): $_"
    }
}

# Merge and deduplicate
$masterList = [System.Collections.Generic.List[object]]::new()
$seenPrompts = [System.Collections.Generic.HashSet[string]]::new()

function Normalize-Prompt([string]$p) {
    if (-not $p) { return "" }
    return ($p -replace '[^a-zA-Z0-9]', '').ToLower()
}

# Add ExamTopics
foreach ($q in $etData) {
    $norm = Normalize-Prompt $q.question
    if (-not [string]::IsNullOrWhiteSpace($norm) -and -not $seenPrompts.Contains($norm)) {
        $seenPrompts.Add($norm) | Out-Null
        $masterList.Add($q)
    }
}

$etCount = $masterList.Count

# Add Tutorials Dojo (avoiding duplicates)
$tdAdded = 0
foreach ($q in $tdData) {
    $norm = Normalize-Prompt $q.question
    if (-not [string]::IsNullOrWhiteSpace($norm) -and -not $seenPrompts.Contains($norm)) {
        $seenPrompts.Add($norm) | Out-Null
        $masterList.Add($q)
        $tdAdded++
    }
}

Write-Host "Added $tdAdded unique questions from Tutorials Dojo ($($tdData.Count - $tdAdded) duplicate questions filtered out)." -ForegroundColor Yellow
Write-Host "Total Master Question Bank Size: $($masterList.Count)" -ForegroundColor Green

# Save Master JSON
$outJsonPath = Join-Path $scriptDir $MasterOutputJson
$masterList | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $outJsonPath -Encoding UTF8
Write-Host "Saved Master JSON to: $outJsonPath" -ForegroundColor Cyan

# Generate Master Anki TSV
$ankiRows = [System.Collections.Generic.List[string]]::new()
$ankiRows.Add("Front`tBack`tTags")

foreach ($q in $masterList) {
    $front = "<b>[$($q.id)] $($q.type.Replace('_', ' ').ToUpper())</b><br><br>"
    $front += "$($q.question)<br><br>"
    if ($q.required_choices_count -gt 1) {
        $front += "<i>(Choose $($q.required_choices_count) answers)</i><br><br>"
    }
    foreach ($opt in $q.options_list) {
        $front += "<b>$($opt.key).</b> $($opt.text)<br>"
    }

    $back = "<h3 style='color:green;'>Correct Answer: $($q.correct_answers -join ', ')</h3>"
    if ($q.explanation) {
        $back += "<b>Explanation & References:</b><br><p>$($q.explanation)</p>"
    }
    if ($q.source_url) {
        $back += "<hr><small><a href='$($q.source_url)'>Source Reference</a></small>"
    }

    $frontClean = $front -replace "`t", " " -replace "`r?`n", " "
    $backClean = $back -replace "`t", " " -replace "`r?`n", " "
    $tag = "AWS_DOP-C02_Master"

    $ankiRows.Add("$frontClean`t$backClean`t$tag")
}

$outAnkiPath = Join-Path $scriptDir $MasterAnkiTsv
[System.IO.File]::WriteAllLines($outAnkiPath, $ankiRows, [System.Text.Encoding]::UTF8)
Write-Host "Saved Master Anki TSV ($($ankiRows.Count - 1) cards) to: $outAnkiPath" -ForegroundColor Cyan

