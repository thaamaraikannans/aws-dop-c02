# Interactive AWS DOP-C02 Practice Quiz Runner
# Maintained by Thaamaraikannan (@thaamaraikannans) - AWS DOP-C02 Community Question Bank
param(
    [ValidateSet("master", "bank_a", "bank_b", "")]
    [string]$Dataset = "",
    [ValidateSet("random", "sequential")]
    [string]$Mode = "random",
    [int]$Count = 10
)

$dataDir = Join-Path (Split-Path -Parent $PSScriptRoot) "data"

Clear-Host
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   AWS DevOps Engineer - Professional (DOP-C02) Practice    " -ForegroundColor Yellow
Write-Host "   Community Question Bank by @thaamaraikannans             " -ForegroundColor DarkGray
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

if (-not $Dataset) {
    Write-Host "Choose question bank:"
    Write-Host "  [1] Master Bank (839 questions - Core + Practice Sets 1-23)"
    Write-Host "  [2] Core Bank (410 questions)"
    Write-Host "  [3] Practice Sets 1-23 (429 questions)"
    Write-Host ""
    $dsChoice = Read-Host "Enter choice [1]"
    $Dataset = switch ($dsChoice) {
        "2" { "bank_a" }
        "3" { "bank_b" }
        default { "master" }
    }
}

$fileMap = @{
    "master" = "dop_c02_master_questions.json"
    "bank_a" = "dop_c02_bank_a.json"
    "bank_b" = "dop_c02_bank_b.json"
}
$jsonPath = Join-Path $dataDir $fileMap[$Dataset]

if (-not (Test-Path $jsonPath)) {
    Write-Error "Could not find question bank at $jsonPath"
    exit 1
}

$questions = Get-Content -LiteralPath $jsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
$totalAvailable = $questions.Count

Write-Host ""
Write-Host "Loaded $totalAvailable questions from $($fileMap[$Dataset])." -ForegroundColor Green

$inputMode = Read-Host "Mode: [1] Random Practice  [2] Sequential from Q#1  (Default: 1)"
if ($inputMode -eq "2") { $Mode = "sequential" }

$inputCount = Read-Host "How many questions would you like to practice? (1-$totalAvailable, Default: $Count)"
if ($inputCount -match '^\d+$') { $Count = [Math]::Min($totalAvailable, [Math]::Max(1, [int]$inputCount)) }
$Count = [Math]::Min($totalAvailable, $Count)

$selected = if ($Mode -eq "random") {
    $questions | Get-Random -Count $Count
} else {
    $questions | Select-Object -First $Count
}

$score = 0
$qIndex = 0

foreach ($q in $selected) {
    $qIndex++
    Clear-Host
    Write-Host "[$qIndex / $Count] $($q.id) (Question #$($q.question_number))" -ForegroundColor Cyan
    Write-Host "Type: $($q.type.Replace('_', ' ').ToUpper())" -ForegroundColor DarkGray
    if ($q.required_choices_count -gt 1) {
        Write-Host ">> Please select $($q.required_choices_count) options (e.g. 'A, C' or 'ACF') <<" -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host $q.question -ForegroundColor White
    Write-Host ""

    foreach ($opt in $q.options_list) {
        Write-Host "  [$($opt.key)] $($opt.text)" -ForegroundColor Gray
    }
    Write-Host ""

    $userAns = (Read-Host "Your Answer").ToUpper() -replace '[^A-G]', ''
    $userArr = ($userAns.ToCharArray() | Select-Object -Unique | Sort-Object) -join ""
    $expectedArr = ($q.correct_answers | Sort-Object) -join ""

    Write-Host ""
    if (-not $expectedArr) {
        Write-Host "No verified answer recorded for this question yet." -ForegroundColor Yellow
    } elseif ($userArr -eq $expectedArr) {
        Write-Host "CORRECT! Well done." -ForegroundColor Green
        $score++
    } else {
        Write-Host "INCORRECT." -ForegroundColor Red
        Write-Host "Your Answer:     $userArr" -ForegroundColor Red
        Write-Host "Correct Answer:  $($q.correct_answers -join ', ')" -ForegroundColor Green
    }

    if ($q.explanation) {
        Write-Host ""
        Write-Host "Explanation:" -ForegroundColor Yellow
        Write-Host $q.explanation -ForegroundColor DarkCyan
    }

    Write-Host ""
    Read-Host "Press [Enter] for next question..."
}

Clear-Host
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   Quiz Complete! Final Score: $score / $Count ($([Math]::Round($score/$Count * 100, 1))%)   " -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
