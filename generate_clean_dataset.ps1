Add-Type -AssemblyName System.Web

function Clean-HtmlText([string]$text) {
    if (-not $text) { return "" }
    # Double decode for nested HTML entities like &amp;gt; -> &gt; -> >
    $t = [System.Web.HttpUtility]::HtmlDecode($text)
    $t = [System.Web.HttpUtility]::HtmlDecode($t)
    $t = $t -replace '<[^>]+>', ' '
    $t = $t -replace '&nbsp;', ' '
    # Normalize common encoding glitches
    $t = $t -replace 'â€™', "'"
    $t = $t -replace 'â€œ', '"'
    $t = $t -replace 'â€', '"'
    $t = $t -replace 'â€“', '-'
    $t = $t -replace '\s+', ' '
    return $t.Trim()
}

$cacheDir = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\.examtopics_cache'
$files = Get-ChildItem -LiteralPath $cacheDir -Filter "*.html"

$items = @()

foreach ($f in $files) {
    $html = [System.IO.File]::ReadAllText($f.FullName, [System.Text.Encoding]::UTF8)
    if ($html -match 'Question\s*#:\s*(\d+)[\s\S]*?Topic\s*#:\s*(\d+)') {
        $qNum = [int]$matches[1]
        $tNum = [int]$matches[2]
        
        # URL
        $url = ""
        if ($html -match '<link\s+rel="canonical"\s+href="([^"]+)"') {
            $url = $matches[1]
        } elseif ($html -match 'https://www\.examtopics\.com/discussions/amazon/view/[^"''\s>]+') {
            $url = $matches[0]
        }
        
        # Question card text
        if ($html -match '(?s)<p class="card-text">(.*?)</p>') {
            $rawBody = $matches[1]
            
            # Options split
            $newlineBody = $rawBody -replace '(?i)<br\s*/?>', "`n"
            $lines = $newlineBody -split "`n"
            
            $qLines = @()
            $optionsMap = [ordered]@{}
            $optionsList = @()
            $currentKey = $null
            $currentOptText = ""
            
            foreach ($line in $lines) {
                $trimmed = Clean-HtmlText $line
                if (-not $trimmed) { continue }
                
                if ($trimmed -match '^([A-F])\.\s*(.*)$') {
                    if ($currentKey) {
                        $optStr = $currentOptText.Trim()
                        $optionsMap[$currentKey] = $optStr
                        $optionsList += [PSCustomObject]@{ key = $currentKey; text = $optStr }
                    }
                    $currentKey = $matches[1]
                    $currentOptText = $matches[2]
                } elseif ($currentKey) {
                    $currentOptText += " " + $trimmed
                } else {
                    $qLines += $trimmed
                }
            }
            if ($currentKey) {
                $optStr = $currentOptText.Trim()
                $optionsMap[$currentKey] = $optStr
                $optionsList += [PSCustomObject]@{ key = $currentKey; text = $optStr }
            }
            
            $questionPrompt = ($qLines -join " ").Trim()
            $questionPrompt = $questionPrompt -replace '(?i)\s*Show Suggested Answer\s*$', ''
            
            # Multi-choice detection
            $chooseCount = 1
            if ($questionPrompt -match '(?i)Choose\s+two') {
                $chooseCount = 2
            } elseif ($questionPrompt -match '(?i)Choose\s+three') {
                $chooseCount = 3
            } elseif ($questionPrompt -match '(?i)Choose\s+(\d+)') {
                $chooseCount = [int]$matches[1]
            }
            $qType = if ($chooseCount -gt 1) { "multiple_choice" } else { "single_choice" }
            
            # Comments & Discussions
            $commentBlocks = [regex]::Matches($html, '(?s)<div[^>]*class="[^"]*media comment-container[^"]*"[^>]*>(.*?)</div>\s*</div>\s*</div>')
            $discussions = @()
            $voteCounts = [ordered]@{}
            $topExplanation = ""
            $topUpvotes = -1
            
            foreach ($cb in $commentBlocks) {
                $cHtml = $cb.Groups[1].Value
                
                # Username
                $author = "Anonymous"
                if ($cHtml -match '<h5[^>]*class="[^"]*comment-username[^"]*"[^>]*>(.*?)</h5>') {
                    $author = Clean-HtmlText $matches[1]
                }
                
                # Selected answer
                $selAns = ""
                if ($cHtml -match 'Selected Answer:\s*<span><strong>(.*?)</strong></span>') {
                    $selAns = Clean-HtmlText $matches[1]
                } elseif ($cHtml -match 'Selected Answer:\s*([A-F]+)') {
                    $selAns = Clean-HtmlText $matches[1]
                }
                
                # Upvotes
                $upvotes = 0
                if ($cHtml -match '<span[^>]*class="[^"]*upvote-count[^"]*"[^>]*>(\d+)') {
                    $upvotes = [int]$matches[1]
                }
                
                # Content
                $commentContent = ""
                if ($cHtml -match '(?s)<div class="comment-content">(.*?)</div>') {
                    $commentContent = Clean-HtmlText $matches[1]
                }
                
                # Skip promo/spam links
                if ($commentContent -match 'http.*?(?:lc\.cx|bit\.ly|examtopics)' -and $commentContent.Length -lt 100) {
                    continue
                }
                
                if ($selAns) {
                    $cleanAnsLetters = [regex]::Matches($selAns, '[A-F]')
                    foreach ($al in $cleanAnsLetters) {
                        $let = $al.Value
                        $weight = [Math]::Max(1, $upvotes)
                        if ($voteCounts.Contains($let)) {
                            $voteCounts[$let] += $weight
                        } else {
                            $voteCounts[$let] = $weight
                        }
                    }
                }
                
                if ($commentContent -and $upvotes -gt $topUpvotes -and $commentContent.Length -gt 25) {
                    $topUpvotes = $upvotes
                    $topExplanation = $commentContent
                }
                
                if ($commentContent -or $selAns) {
                    $discussions += [PSCustomObject]@{
                        author = $author
                        selected_answer = $selAns
                        upvotes = $upvotes
                        comment = $commentContent
                    }
                }
            }
            
            # Determine correct answers based on community votes / chooseCount
            $correctAnswersList = [System.Collections.Generic.List[string]]::new()
            if ($voteCounts.Count -gt 0) {
                $sortedVotes = $voteCounts.GetEnumerator() | Sort-Object -Property Value -Descending
                $take = [Math]::Min($chooseCount, $sortedVotes.Count)
                $tempAns = @()
                for ($i = 0; $i -lt $take; $i++) {
                    $tempAns += [string]$sortedVotes[$i].Key
                }
                foreach ($ansKey in ($tempAns | Sort-Object)) {
                    $correctAnswersList.Add($ansKey)
                }
            }
            
            $item = [PSCustomObject]@{
                id = ("DOP-C02-Q{0:D3}" -f $qNum)
                topic = $tNum
                question_number = $qNum
                exam = "AWS Certified DevOps Engineer - Professional (DOP-C02)"
                type = $qType
                required_choices_count = $chooseCount
                question = $questionPrompt
                options = [PSCustomObject]$optionsMap
                options_list = $optionsList
                correct_answers = $correctAnswersList.ToArray()
                community_votes = [PSCustomObject]$voteCounts
                explanation = $topExplanation
                discussions_count = $discussions.Count
                discussions = $discussions
                source_url = $url
            }
            $items += $item
        }
    }
}

$sortedItems = $items | Sort-Object -Property topic, question_number
Write-Output "Successfully processed $($sortedItems.Count) questions."

$cleanJson = $sortedItems | ConvertTo-Json -Depth 10

$outputPath = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\DOP-C02_clean_questions.json'
[System.IO.File]::WriteAllText($outputPath, $cleanJson, [System.Text.Encoding]::UTF8)
Write-Output "Saved clean JSON to $outputPath"

$primaryPath = 'c:\Users\SST\LocalCodes\testing\Scripts\examtopics-scraper\DOP-C02 questions.json'
[System.IO.File]::WriteAllText($primaryPath, $cleanJson, [System.Text.Encoding]::UTF8)
Write-Output "Updated primary JSON file: $primaryPath"
