# Interactive AWS DOP-C02 Practice Quiz Runner
param(
    [string]$Mode = "random", # 'random' or 'sequential'
    [int]$Count = 10,
    [string]$JsonFile = "DOP-C02 questions.json"
)

$jsonPath = Join-Path $PSScriptRoot $JsonFile
if (-not (Test-Path $jsonPath)) {
    Write-Error "Could not find $jsonPath"
    exit 1
}

$questions = Get-Content -LiteralPath $jsonPath -Raw | ConvertFrom-Json
$totalAvailable = $questions.Count

Clear-Host
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   AWS DevOps Engineer - Professional (DOP-C02) Practice   " -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Total Questions Available: $totalAvailable"
Write-Host ""

$inputMode = Read-Host "Mode: [1] Random Practice  [2] Sequential from Q#1  (Default: 1)"
if ($inputMode -eq "2") { $Mode = "sequential" }

$inputCount = Read-Host "How many questions would you like to practice? (Default: 10)"
if ($inputCount -match '^\d+$') { $Count = [int]$inputCount }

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
    Write-Host "[$qIndex / $Count] $($q.id) (Topic $($q.topic) - Question $($q.question_number))" -ForegroundColor Cyan
    Write-Host "Type: $($q.type.Replace('_', ' ').ToUpper())" -ForegroundColor DarkGray
    if ($q.required_choices_count -gt 1) {
        Write-Host ">> Please select $($q.required_choices_count) options (e.g. 'A, C' or 'ADF') <<" -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host $q.question -ForegroundColor White
    Write-Host ""

    foreach ($opt in $q.options_list) {
        Write-Host "  [$($opt.key)] $($opt.text)" -ForegroundColor Gray
    }
    Write-Host ""

    $userAns = (Read-Host "Your Answer").ToUpper() -replace '[^A-G]', ''
    $userArr = ($userAns.ToCharArray() | Sort-Object) -join ""
    $expectedArr = ($q.correct_answers | Sort-Object) -join ""

    Write-Host ""
    if ($userArr -eq $expectedArr) {
        Write-Host "CORRECT! Well done." -ForegroundColor Green
        $score++
    } else {
        Write-Host "INCORRECT." -ForegroundColor Red
        Write-Host "Your Answer:     $userArr" -ForegroundColor Red
        Write-Host "Correct Answer:  $($q.correct_answers -join ', ')" -ForegroundColor Green
    }

    if ($q.explanation) {
        Write-Host ""
        Write-Host "Explanation / Community Notes:" -ForegroundColor Yellow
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

