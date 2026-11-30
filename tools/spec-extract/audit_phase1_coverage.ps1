param(
    [string] $ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path,
    [string] $TraceRoot = 'C:\OpenJ7RefSimProbe'
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$utf8Strict = [System.Text.UTF8Encoding]::new($false, $true)
$coveragePath = Join-Path $ProjectRoot 'docs\spec\COVERAGE.md'
$specRoot = Join-Path $ProjectRoot 'docs\spec'

function Read-Utf8Lines([string] $Path) {
    return [System.IO.File]::ReadAllLines($Path, $utf8Strict)
}

function Test-ReferenceBinVector([object] $Vector) {
    $sourceProperty = $Vector.PSObject.Properties['source']
    return $null -ne $sourceProperty -and $sourceProperty.Value -eq 'reference-bin-emulator'
}

$coverageRows = [System.Collections.Generic.List[object]]::new()
$rowPattern = '^\|\s*`(?<module>MOD\d+)`[^|]*\|\s*`(?<item>SPEC-[^`]+)`\s*\|\s*(?<tier>[ABC])\s*\|\s*(?<status>draft|reviewed|locked)\s*\|\s*(?<count>\d+)\s*\|'
foreach ($line in (Read-Utf8Lines $coveragePath)) {
    if ($line -match $rowPattern) {
        $coverageRows.Add([pscustomobject]@{
            Module = $Matches.module
            Item = $Matches.item
            Tier = $Matches.tier
            Status = $Matches.status
            RecordedCount = [int]$Matches.count
        })
    }
}

$vectorsByItem = @{}
$vectorsByFunction = @{}
$seenVectorIds = @{}
$traceReferences = [System.Collections.Generic.List[object]]::new()
$jsonFiles = @(Get-ChildItem -LiteralPath $specRoot -Directory | ForEach-Object {
    Join-Path $_.FullName 'vectors.json'
} | Where-Object { Test-Path -LiteralPath $_ })
$jsonErrors = [System.Collections.Generic.List[string]]::new()
foreach ($path in $jsonFiles) {
    try {
        $document = [System.IO.File]::ReadAllText($path, $utf8Strict) | ConvertFrom-Json
    } catch {
        $jsonErrors.Add("${path}: $($_.Exception.Message)")
        continue
    }

    $vectorField = $document.PSObject.Properties['vectors']
    if (-not $vectorField) {
        $vectorField = $document.PSObject.Properties['reference_bin_vectors']
    }
    if (-not $vectorField) { continue }

    foreach ($vector in @($vectorField.Value)) {
        $vectorItems = [System.Collections.Generic.List[string]]::new()
        $specItemsProperty = $vector.PSObject.Properties['spec_items']
        if ($specItemsProperty) {
            foreach ($value in @($specItemsProperty.Value)) {
                $item = [string]$value
                if ($item -and -not $vectorItems.Contains($item)) {
                    $vectorItems.Add($item)
                }
            }
        }
        $legacyItemProperty = $vector.PSObject.Properties['spec_item']
        if ($legacyItemProperty) {
            $item = [string]$legacyItemProperty.Value
            if ($item -and -not $vectorItems.Contains($item)) {
                $vectorItems.Add($item)
            }
        }
        if ($vectorItems.Count -eq 0) { continue }

        foreach ($item in $vectorItems) {
            if (-not $vectorsByItem.ContainsKey($item)) {
                $vectorsByItem[$item] = [System.Collections.Generic.List[object]]::new()
            }
            $vectorsByItem[$item].Add($vector)
        }

        $functionIds = [System.Collections.Generic.List[string]]::new()
        $functionProperty = $vector.PSObject.Properties['function_id']
        if ($functionProperty -and $functionProperty.Value) {
            $functionIds.Add([string]$functionProperty.Value)
        }
        $functionIdsProperty = $vector.PSObject.Properties['function_ids']
        if ($functionIdsProperty) {
            foreach ($value in @($functionIdsProperty.Value)) {
                $functionId = [string]$value
                if ($functionId -and -not $functionIds.Contains($functionId)) {
                    $functionIds.Add($functionId)
                }
            }
        }
        foreach ($functionId in $functionIds) {
            if (-not $vectorsByFunction.ContainsKey($functionId)) {
                $vectorsByFunction[$functionId] = [System.Collections.Generic.List[object]]::new()
            }
            $vectorsByFunction[$functionId].Add($vector)
        }

        if ($vector.id) {
            $id = [string]$vector.id
            if ($seenVectorIds.ContainsKey($id)) {
                $seenVectorIds[$id]++
            } else {
                $seenVectorIds[$id] = 1
            }
        }

        $sourceProperty = $vector.PSObject.Properties['source']
        $traceProperty = $vector.PSObject.Properties['trace']
        if ($sourceProperty -and $sourceProperty.Value -eq 'reference-bin-emulator' -and $traceProperty) {
            $trace = $traceProperty.Value
            $hasNamedTraceFields = $false
            foreach ($field in @('ini', 'log')) {
                $pathProperty = $trace.PSObject.Properties[$field]
                $hashProperty = $trace.PSObject.Properties["${field}_sha256"]
                if ($pathProperty -and $hashProperty) {
                    $hasNamedTraceFields = $true
                    $traceReferences.Add([pscustomobject]@{
                        VectorId = [string]$vector.id
                        Field = $field
                        Path = [string]$pathProperty.Value
                        Sha256 = [string]$hashProperty.Value
                    })
                }
            }
            if (-not $hasNamedTraceFields) {
                $pathProperty = $trace.PSObject.Properties['path']
                $hashProperty = $trace.PSObject.Properties['sha256']
                if ($pathProperty -and $hashProperty) {
                    $traceReferences.Add([pscustomobject]@{
                        VectorId = [string]$vector.id
                        Field = 'path'
                        Path = [string]$pathProperty.Value
                        Sha256 = [string]$hashProperty.Value
                    })
                }
            }
        }
    }
}

$traceFiles = @()
if (Test-Path -LiteralPath $TraceRoot) {
    $traceFiles = @(rg --files $TraceRoot -g '*.ini' -g '*.log' | ForEach-Object {
        [System.IO.Path]::GetFullPath($_)
    })
}
$traceFilesByName = @{}
foreach ($traceFile in $traceFiles) {
    $baseName = [System.IO.Path]::GetFileName($traceFile)
    if (-not $traceFilesByName.ContainsKey($baseName)) {
        $traceFilesByName[$baseName] = [System.Collections.Generic.List[string]]::new()
    }
    $traceFilesByName[$baseName].Add($traceFile)
}
$traceFailures = [System.Collections.Generic.List[object]]::new()
$traceVerified = 0
foreach ($reference in $traceReferences) {
    $candidates = @()
    if ([System.IO.Path]::IsPathRooted($reference.Path) -and (Test-Path -LiteralPath $reference.Path)) {
        $candidates = @($reference.Path)
    } elseif (Test-Path -LiteralPath (Join-Path $TraceRoot $reference.Path)) {
        $candidates = @(Join-Path $TraceRoot $reference.Path)
    } elseif (Test-Path -LiteralPath (Join-Path $ProjectRoot $reference.Path)) {
        $candidates = @(Join-Path $ProjectRoot $reference.Path)
    } else {
        $baseName = [System.IO.Path]::GetFileName($reference.Path)
        if ($traceFilesByName.ContainsKey($baseName)) {
            $candidates = @($traceFilesByName[$baseName])
        }
    }

    $hashMatches = @($candidates | Where-Object {
        (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash -eq $reference.Sha256
    })
    if ($hashMatches.Count -gt 0) {
        $traceVerified++
    } else {
        $traceFailures.Add([pscustomobject]@{
            VectorId = $reference.VectorId
            Field = $reference.Field
            Path = $reference.Path
            State = if ($candidates.Count -eq 0) { 'missing' } else { 'hash mismatch' }
        })
    }
}

$tierARows = @($coverageRows | Where-Object Tier -eq 'A')
$tierAFunctions = [System.Collections.Generic.List[object]]::new()
$functionSeen = @{}
foreach ($specPath in (Get-ChildItem -LiteralPath $specRoot -Directory | ForEach-Object {
    Join-Path $_.FullName 'SPEC.md'
} | Where-Object { Test-Path -LiteralPath $_ })) {
    foreach ($line in (Read-Utf8Lines $specPath)) {
        if ($line -notmatch '^\|\s*`(?<item>SPEC-[^`]+)`' -or
            $line -notmatch '\|\s*(?<tier>[ABC])\s*\|\s*$' -or
            $Matches.tier -ne 'A') { continue }

        $itemId = [regex]::Match($line, '^\|\s*`(?<item>SPEC-[^`]+)`').Groups['item'].Value
        foreach ($match in [regex]::Matches($line, '(?<prefix>MOD\d+_FN)(?<first>[0-9A-F]+)(?:\.\.(?<last>[0-9A-F]+))?')) {
            $firstText = $match.Groups['first'].Value
            $lastText = if ($match.Groups['last'].Success) { $match.Groups['last'].Value } else { $firstText }
            $isHex = ($firstText -match '[A-F]' -or $lastText -match '[A-F]')
            $first = if ($isHex) { [Convert]::ToInt32($firstText, 16) } else { [int]$firstText }
            $last = if ($isHex) { [Convert]::ToInt32($lastText, 16) } else { [int]$lastText }
            $isRange = $match.Groups['last'].Success
            if (-not $isRange) {
                $functionId = '{0}{1}' -f $match.Groups['prefix'].Value, $firstText
                if (-not $functionSeen.ContainsKey($functionId)) {
                    $functionSeen[$functionId] = [System.Collections.Generic.List[string]]::new()
                    $tierAFunctions.Add([pscustomobject]@{
                        Function = $functionId
                        Items = $functionSeen[$functionId]
                    })
                }
                if (-not $functionSeen[$functionId].Contains($itemId)) {
                    $functionSeen[$functionId].Add($itemId)
                }
                continue
            }
            for ($functionNumber = $first; $functionNumber -le $last; $functionNumber++) {
                $functionId = '{0}{1:D2}' -f $match.Groups['prefix'].Value, $functionNumber
                if (-not $functionSeen.ContainsKey($functionId)) {
                    $functionSeen[$functionId] = [System.Collections.Generic.List[string]]::new()
                    $tierAFunctions.Add([pscustomobject]@{
                        Function = $functionId
                        Items = $functionSeen[$functionId]
                    })
                }
                if (-not $functionSeen[$functionId].Contains($itemId)) {
                    $functionSeen[$functionId].Add($itemId)
                }
            }
        }
    }
}
$shortTierAFunctions = [System.Collections.Generic.List[object]]::new()
foreach ($functionRow in $tierAFunctions) {
    $functionVectors = @()
    if ($vectorsByFunction.ContainsKey($functionRow.Function)) {
        $functionVectors = @($vectorsByFunction[$functionRow.Function])
    }
    $referenceCount = @($functionVectors | Where-Object { Test-ReferenceBinVector $_ }).Count
    if ($referenceCount -lt 3) {
        $shortTierAFunctions.Add([pscustomobject]@{
            Function = $functionRow.Function
            Items = @($functionRow.Items)
            ReferenceVectors = $referenceCount
        })
    }
}
$referenceVectorRows = [System.Collections.Generic.List[object]]::new()
$countMismatches = [System.Collections.Generic.List[object]]::new()
$shortTierA = [System.Collections.Generic.List[object]]::new()
$unlockedTierA = [System.Collections.Generic.List[object]]::new()
foreach ($row in $coverageRows) {
    $vectors = @()
    if ($vectorsByItem.ContainsKey($row.Item)) {
        $vectors = @($vectorsByItem[$row.Item])
    }
    $referenceCount = @($vectors | Where-Object { Test-ReferenceBinVector $_ }).Count
    if ($row.RecordedCount -ne $vectors.Count) {
        $countMismatches.Add([pscustomobject]@{
            Item = $row.Item
            Recorded = $row.RecordedCount
            Actual = $vectors.Count
        })
    }
    if ($row.Tier -eq 'A') {
        $referenceVectorRows.Add([pscustomobject]@{
            Item = $row.Item
            Status = $row.Status
            TotalVectors = $vectors.Count
            ReferenceVectors = $referenceCount
        })
        if ($referenceCount -lt 3) { $shortTierA.Add($row.Item) }
        if ($row.Status -ne 'locked') { $unlockedTierA.Add($row.Item) }
    }
}

$duplicateIds = @($seenVectorIds.GetEnumerator() | Where-Object Value -gt 1)
Write-Output "Specification root: $ProjectRoot"
Write-Output "Coverage rows: $($coverageRows.Count); Tier A contracts: $($tierARows.Count); vector JSON files: $($jsonFiles.Count)"
Write-Output "Tier A locked: $(@($tierARows | Where-Object Status -eq 'locked').Count) / $($tierARows.Count)"
Write-Output "Tier A with >=3 reference-BIN vectors: $($tierARows.Count - $shortTierA.Count) / $($tierARows.Count)"
Write-Output "Tier-A functions enumerated in SPEC tables: $($tierAFunctions.Count); with >=3 reference-BIN vectors: $($tierAFunctions.Count - $shortTierAFunctions.Count) / $($tierAFunctions.Count)"
Write-Output "Coverage/vector count mismatches: $($countMismatches.Count)"
Write-Output "Duplicate vector IDs: $($duplicateIds.Count); invalid JSON/UTF-8 files: $($jsonErrors.Count)"
Write-Output "Reference trace files: $traceVerified / $($traceReferences.Count) hash-verified; failures: $($traceFailures.Count)"
Write-Output 'Tier A contracts already meeting the reference-vector count:'
foreach ($row in ($referenceVectorRows | Where-Object { $_.ReferenceVectors -ge 3 })) {
    Write-Output ("  {0}: {1} reference-BIN vectors, {2}" -f $row.Item, $row.ReferenceVectors, $row.Status)
}

if ($unlockedTierA.Count -gt 0) {
    Write-Output "Tier A not locked: $($unlockedTierA -join ', ')"
}
if ($unlockedTierA.Count -gt 0 -or $shortTierA.Count -gt 0) {
    Write-Output 'Phase 1 Tier-A evidence gate: FAIL (a Tier-A contract is not locked or lacks the required vectors).'
} else {
    Write-Output 'Phase 1 Tier-A evidence gate: PASS.'
}
if ($shortTierA.Count -gt 0) {
    Write-Output 'Tier A below three reference-BIN vectors:'
    foreach ($row in ($referenceVectorRows | Where-Object { $_.ReferenceVectors -lt 3 })) {
        Write-Output ("  {0}: {1} reference-BIN, {2} total, {3}" -f $row.Item, $row.ReferenceVectors, $row.TotalVectors, $row.Status)
    }
}
if ($shortTierAFunctions.Count -gt 0) {
    Write-Output 'Tier-A functions below three reference-BIN vectors:'
    foreach ($row in $shortTierAFunctions) {
        Write-Output ("  {0}: {1} vectors; spec-items: {2}" -f $row.Function, $row.ReferenceVectors, ($row.Items -join ', '))
    }
}
if ($countMismatches.Count -gt 0) {
    Write-Output 'Coverage/vector count mismatches:'
    foreach ($row in $countMismatches) {
        Write-Output ("  {0}: coverage={1}, JSON={2}" -f $row.Item, $row.Recorded, $row.Actual)
    }
}
foreach ($errorText in $jsonErrors) { Write-Output "JSON ERROR: $errorText" }
foreach ($failure in $traceFailures) {
    Write-Output ("TRACE {0}: {1} {2} ({3})" -f $failure.VectorId, $failure.Field, $failure.Path, $failure.State)
}

if ($jsonErrors.Count -gt 0 -or $duplicateIds.Count -gt 0 -or $traceFailures.Count -gt 0) { exit 2 }
if ($countMismatches.Count -gt 0 -or $shortTierA.Count -gt 0 -or $unlockedTierA.Count -gt 0 -or $shortTierAFunctions.Count -gt 0) { exit 1 }
