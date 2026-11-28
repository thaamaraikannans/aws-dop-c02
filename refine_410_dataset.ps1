Add-Type -AssemblyName System.Web

function Clean-Text([string]$text) {
    if (-not $text) { return "" }
    $t = [System.Web.HttpUtility]::HtmlDecode($text)
    $t = [System.Web.HttpUtility]::HtmlDecode($t)
    $t = $t -replace '<[^>]+>', ' '
    $t = $t -replace '&nbsp;', ' '
    $t = $t -replace 'Show\s+Suggested\s+Answer\s*$', ''
    $t = $t -replace 'â€™', "'"
    $t = $t -replace 'â€œ', '"'
    $t = $t -replace 'â€', '"'
    $t = $t -replace 'â€“', '-'
    $t = $t -replace '\s+', ' '
    return $t.Trim()
}

$inputPath = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\DOP-C02 questions.json'
$rawList = Get-Content -LiteralPath $inputPath -Raw | ConvertFrom-Json

Write-Output "Processing $($rawList.Count) questions..."

$processedList = @()

foreach ($item in $rawList) {
    # 1. Topic & Question Number
    $topicNum = 1
    $qNum = 0
    if ($item.url -match 'topic-(\d+)-question-(\d+)') {
        $topicNum = [int]$matches[1]
        $qNum = [int]$matches[2]
    } elseif ($item.question_no -match 'topic\s+(\d+)\s+question\s+(\d+)') {
        $topicNum = [int]$matches[1]
        $qNum = [int]$matches[2]
    }

    $qId = ("DOP-C02-Q{0:D3}" -f $qNum)

    # 2. Clean Question Prompt
    $cleanPrompt = Clean-Text $item.question
    # Strip any trailing button text
    $cleanPrompt = $cleanPrompt -replace '(?i)\s*Show Suggested Answer\s*$', ''

    # 3. Clean Options
    $cleanOptionsMap = [ordered]@{}
    $cleanOptionsList = @()
    if ($item.options) {
        foreach ($prop in $item.options.psobject.Properties) {
            $optKey = $prop.Name.Trim()
            $optVal = Clean-Text $prop.Value
            $cleanOptionsMap[$optKey] = $optVal
            $cleanOptionsList += [PSCustomObject]@{
                key = $optKey
                text = $optVal
            }
        }
    }

    # 4. Multi-choice detection
    $chooseCount = 1
    if ($cleanPrompt -match '(?i)Choose\s+two') {
        $chooseCount = 2
    } elseif ($cleanPrompt -match '(?i)Choose\s+three') {
        $chooseCount = 3
    } elseif ($cleanPrompt -match '(?i)Choose\s+(\d+)') {
        $chooseCount = [int]$matches[1]
    }
    $qType = if ($chooseCount -gt 1) { "multiple_choice" } else { "single_choice" }

    # 5. Clean Discussions and Vote Counts
    $cleanDiscussions = @()
    $voteCounts = [ordered]@{}
    $topExplanation = ""
    $topUpvotes = -1

    if ($item.discussion) {
        foreach ($c in $item.discussion) {
            $cleanC = Clean-Text $c
            if (-not $cleanC) { continue }

            # Extract selected answer
            $selAns = ""
            if ($cleanC -match 'Selected Answer:\s*([A-F]+)') {
                $selAns = $matches[1]
                $cleanC = $cleanC -replace 'Selected Answer:\s*[A-F]+\s*', ''
            }

            # Extract upvotes
            $upvotes = 0
            if ($cleanC -match 'upvoted\s+(\d+)\s+time') {
                $upvotes = [int]$matches[1]
            }

            # Strip UI buttons
            $cleanComment = $cleanC -replace 'upvoted\s+\d+\s+times?\s*Submit\s+Cancel', ''
            $cleanComment = $cleanComment -replace 'Submit\s+Cancel', ''
            $cleanComment = $cleanComment.Trim()

            # Skip promo links
            if ($cleanComment -match 'http.*?(?:lc\.cx|bit\.ly|examtopics)' -and $cleanComment.Length -lt 120) {
                continue
            }

            # Tally votes
            if ($selAns) {
                foreach ($letterMatch in [regex]::Matches($selAns, '[A-F]')) {
                    $let = $letterMatch.Value
                    $weight = [Math]::Max(1, $upvotes)
                    if ($voteCounts.Contains($let)) {
                        $voteCounts[$let] += $weight
                    } else {
                        $voteCounts[$let] = $weight
                    }
                }
            }

            if ($cleanComment -and $cleanComment.Length -gt 35 -and $upvotes -gt $topUpvotes) {
                $topUpvotes = $upvotes
                $topExplanation = $cleanComment
            }

            if ($cleanComment -or $selAns) {
                $cleanDiscussions += [PSCustomObject]@{
                    selected_answer = $selAns
                    upvotes = $upvotes
                    comment = $cleanComment
                }
            }
        }
    }

    # Fallback to vote_counts from scraper if discussion parsing had fewer
    if ($item.vote_counts -and $voteCounts.Count -eq 0) {
        foreach ($prop in $item.vote_counts.psobject.Properties) {
            $voteCounts[$prop.Name] = [int]$prop.Value
        }
    }

    # 6. Correct answers determination
    $answersList = [System.Collections.Generic.List[string]]::new()
    if ($chooseCount -gt 1 -and $voteCounts.Count -gt 0) {
        $sortedVotes = $voteCounts.GetEnumerator() | Sort-Object -Property Value -Descending
        $take = [Math]::Min($chooseCount, $sortedVotes.Count)
        $temp = @()
        for ($i = 0; $i -lt $take; $i++) {
            $temp += [string]$sortedVotes[$i].Key
        }
        foreach ($k in ($temp | Sort-Object)) {
            $answersList.Add($k)
        }
    } elseif ($item.most_voted) {
        $answersList.Add($item.most_voted.Trim())
    } elseif ($voteCounts.Count -gt 0) {
        $topLetter = ($voteCounts.GetEnumerator() | Sort-Object -Property Value -Descending | Select-Object -First 1).Key
        $answersList.Add($topLetter)
    }

    $processedItem = [PSCustomObject]@{
        id = $qId
        topic = $topicNum
        question_number = $qNum
        exam = "AWS Certified DevOps Engineer - Professional (DOP-C02)"
        type = $qType
        required_choices_count = $chooseCount
        question = $cleanPrompt
        options = [PSCustomObject]$cleanOptionsMap
        options_list = $cleanOptionsList
        correct_answers = $answersList.ToArray()
        community_votes = [PSCustomObject]$voteCounts
        explanation = $topExplanation
        discussions_count = $cleanDiscussions.Count
        discussions = $cleanDiscussions
        source_url = $item.url
    }

    $processedList += $processedItem
}

$sortedFinal = $processedList | Sort-Object -Property topic, question_number

$finalJson = $sortedFinal | ConvertTo-Json -Depth 10

$cleanPath = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\DOP-C02_clean_questions.json'
[System.IO.File]::WriteAllText($cleanPath, $finalJson, [System.Text.Encoding]::UTF8)

$primaryPath = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\DOP-C02 questions.json'
[System.IO.File]::WriteAllText($primaryPath, $finalJson, [System.Text.Encoding]::UTF8)

Write-Output "Successfully saved clean dataset to:"
Write-Output "  -> $cleanPath"
Write-Output "  -> $primaryPath"

