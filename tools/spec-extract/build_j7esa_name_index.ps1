param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path,
    [switch]$CrosswalkOnly
)

$ErrorActionPreference = 'Stop'
$utf8 = [System.Text.UTF8Encoding]::new($false)
$emdash = [char]0x2014
$specRoot = Join-Path $Root 'docs\spec'
$generated = Join-Path $specRoot '_generated'
$cfg = Get-Content (Join-Path $generated 'cfg.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$j7 = Get-Content (Join-Path $generated 'j7_structure.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$xref = Get-Content (Join-Path $generated 'source-xref.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$flagLabelsPath = Join-Path $generated 'j7esa-config-bit-labels.json'
$flagLabels = if (Test-Path -LiteralPath $flagLabelsPath) {
    Get-Content $flagLabelsPath -Raw -Encoding UTF8 | ConvertFrom-Json
} else { $null }
$listing = Get-Content (Join-Path $generated 'asem-candidate.lst') -Encoding Default

function Normalize-Address([string]$Value) {
    $number = [Convert]::ToInt32(($Value -replace '^0x', ''), 16)
    return '0x' + $number.ToString('X4')
}

$labelsByAddress = @{}
$labelPattern = '^\s*\d+(?:\+\s*\d+\s+|:\s+)(?:\d+\s+)?([0-9A-F]{4,8})\s+([A-Za-z_][A-Za-z0-9_]*):'
foreach ($line in $listing) {
    if ($line -match $labelPattern) {
        $address = Normalize-Address ('0x' + $Matches[1])
        if (-not $labelsByAddress.ContainsKey($address)) {
            $labelsByAddress[$address] = [System.Collections.Generic.List[string]]::new()
        }
        if (-not $labelsByAddress[$address].Contains($Matches[2])) {
            $labelsByAddress[$address].Add($Matches[2])
        }
    }
}

# At seven vectors, the listing marks the public function in a comment before
# the bytes instead of using a label on the address row. Names were verified.
$publicVectors = @{
    '0x000B' = 'TF0'
    '0x0013' = 'IE1'
    '0x0043' = 'IADC'
    '0x004B' = 'IEX2'
    '0x0053' = 'IEX3'
    '0x005B' = 'IEX4'
    '0x0063' = 'IEX5'
}

$functionNames = [System.Collections.Generic.List[object]]::new()
foreach ($function in $cfg.functions) {
    $address = Normalize-Address $function.entry
    $labels = @()
    if ($labelsByAddress.ContainsKey($address)) {
        $labels = @($labelsByAddress[$address])
    }
    if ($labels.Count -eq 0 -and $publicVectors.ContainsKey($address)) {
        $labels = @($publicVectors[$address])
        $status = 'source-public-vector-name'
    } elseif ($labels.Count -gt 0) {
        $semantic = @($labels | Where-Object { $_ -notmatch '^code_[0-9A-F]+$' })
        if ($semantic.Count -eq 1) {
            $name = $semantic[0]
            $status = if ($labels.Count -gt 1) { 'semantic-entry-label-with-aliases' } else { 'exact-entry-label' }
        } elseif ($semantic.Count -gt 1) {
            $name = $semantic -join ' / '
            $status = 'ambiguous-entry-labels'
        } else {
            $name = $labels[0]
            $status = if ($labels.Count -gt 1) { 'generic-entry-label-with-aliases' } else { 'exact-generic-entry-label' }
        }
    } else {
        $name = $null
        $status = 'no-exact-source-symbol'
    }
    if ($status -eq 'source-public-vector-name') { $name = $labels[0] }
    $functionNames.Add([pscustomobject]@{
        id = $function.id
        entry = $address
        name = $name
        aliases = @($labels)
        status = $status
        evidence = 'asem-candidate.lst; exact CFG entry label or public vector declaration'
    })
}

$j7ByAddress = @{}
$j7AddressEntries = @{}
$j7Ranges = [System.Collections.Generic.List[object]]::new()
foreach ($record in $j7.files[0].records) {
    if ($record.address_decoded) {
        $address = Normalize-Address $record.address_decoded
        if (-not $j7ByAddress.ContainsKey($address)) {
            $j7ByAddress[$address] = [System.Collections.Generic.List[object]]::new()
        }
        $j7ByAddress[$address].Add([pscustomobject]@{
            name = ([string]$record.name).Trim()
            type = $record.type_name
            shape = $record.shape
        })
        if ($record.table_size_bytes_candidate -and [int]$record.table_size_bytes_candidate -gt 1) {
            $start = [Convert]::ToInt32(($address -replace '^0x', ''), 16)
            $j7Ranges.Add([pscustomobject]@{
                start = $start
                end = $start + [int]$record.table_size_bytes_candidate
                name = ([string]$record.name).Trim()
                address = $address
                type = $record.type_name
            })
        }
    }
    if ($record.address_entries_decoded) {
        foreach ($slot in $record.address_entries_decoded) {
            if (-not $slot -or $slot -eq '0xFFFFFFFF') { continue }
            $address = Normalize-Address $slot
            if (-not $j7AddressEntries.ContainsKey($address)) {
                $j7AddressEntries[$address] = [System.Collections.Generic.List[object]]::new()
            }
            $j7AddressEntries[$address].Add([pscustomobject]@{
                name = ([string]$record.name).Trim()
                type = $record.type_name
                shape = $record.shape
            })
        }
    }
}

$flagLabelsByAddress = @{}
if ($flagLabels) {
    foreach ($label in $flagLabels.labels) {
        $address = Normalize-Address $label.address
        if (-not $flagLabelsByAddress.ContainsKey($address)) {
            $flagLabelsByAddress[$address] = [System.Collections.Generic.List[string]]::new()
        }
        $flagLabelsByAddress[$address].Add(('{0}: {1}' -f $label.bit, $label.label))
    }
}

# These names summarize source-proven roles for CODE locations that are not
# standalone `.j7` records. They do not claim a calibration display name.
$sourceDerivedCodeNames = @{
    '0x0A2A' = 'Coolant-indexed idle-control threshold lookup (MOD08_TBL24)'
    '0x5ED0' = 'Injection-event record lookup base; two data-indexed byte reads'
    '0x5EE0' = 'Cylinder-index bit-mask table'
    '0x5EF5' = 'CE-lamp function-flag byte'
    '0x5EF9' = 'Additional-output function configuration bytes'
    '0x5F9D' = 'Initial filter-attenuator switching point'
    '0x5F9E' = 'Initial filter-integrator time constant'
    '0x5F9F' = 'Test/channel-select control byte'
    '0x5FB3' = 'Diagnostic event-count threshold byte 1'
    '0x5FB4' = 'Diagnostic event-count threshold byte 2'
    '0x5FB5' = 'Coolant plausibility diagnostic threshold byte 1'
    '0x5FB6' = 'Coolant plausibility diagnostic threshold byte 2'
    '0x5FDB' = 'Misfire stable-count release threshold'
    '0x5FF8' = 'Initial injection-phase state byte 1'
    '0x5FF9' = 'Initial injection-phase state byte 2'
    '0xA358' = 'ADC7 conversion-table low-byte base'
    '0xA458' = 'ADC7 conversion-table high-byte base'
    '0xBBAA' = 'Diagnostic response IDATA-address list'
    '0xBBB6' = 'Diagnostic response XDATA-byte-address list'
    '0xBBC0' = 'Diagnostic response XDATA-word-address list'
    '0xCA07' = 'Diagnostic code table: first byte of each code pair'
    '0xCA08' = 'Diagnostic code table: second byte of each code pair'
    '0xCA87' = 'Indexed diagnostic-slot event-status transform table'
}

$codeReferences = [System.Collections.Generic.List[object]]::new()
$codeAddressSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$codeContractFiles = @(Get-ChildItem $specRoot -Recurse -Filter SPEC.md | Where-Object {
    $_.FullName -notmatch '[\\/](_generated|unassigned)[\\/]'
})
$codeContractFiles += @(
    (Join-Path $specRoot 'j7esa\heater.md'),
    (Join-Path $specRoot 'j7esa\fuel-cut.md')
) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | ForEach-Object { Get-Item -LiteralPath $_ }
foreach ($file in $codeContractFiles) {
    $text = Get-Content $file.FullName -Raw -Encoding UTF8
    foreach ($match in [regex]::Matches($text, 'CODE\[0x([0-9A-Fa-f]{4,8})(?:\s*(?:\+|-)\s*[^\]]+)?\]')) {
        [void]$codeAddressSet.Add((Normalize-Address ('0x' + $match.Groups[1].Value)))
    }
}
foreach ($address in @($codeAddressSet | Sort-Object { [Convert]::ToInt32(($_ -replace '^0x', ''), 16) })) {
    $entries = [System.Collections.Generic.List[object]]::new()
    if ($j7ByAddress.ContainsKey($address)) {
        foreach ($entry in $j7ByAddress[$address]) {
            if ($entry.name) { $entries.Add($entry) }
        }
    }
    $names = @($entries | ForEach-Object { $_.name } | Where-Object { $_ })
    $number = [Convert]::ToInt32(($address -replace '^0x', ''), 16)
    if ($names.Count -eq 0 -and $j7AddressEntries.ContainsKey($address)) {
        foreach ($entry in $j7AddressEntries[$address]) {
            if ($entry.name -and $names -notcontains $entry.name) { $names += $entry.name }
        }
        if ($flagLabelsByAddress.ContainsKey($address)) {
            $names += @($flagLabelsByAddress[$address] | ForEach-Object { 'bit ' + $_ })
        }
    }
    $rangeEntry = $j7Ranges | Where-Object { $_.start -le $number -and $number -lt $_.end } | Select-Object -First 1
    if ($names.Count -eq 0 -and $rangeEntry) {
        $names = @('{0} (record starts at {1})' -f $rangeEntry.name, $rangeEntry.address)
    }
    $semanticName = if ($sourceDerivedCodeNames.ContainsKey($address)) { $sourceDerivedCodeNames[$address] } else { $null }
    if (-not $semanticName -and $rangeEntry -and $rangeEntry.address -ne $address) {
        $offset = $number - $rangeEntry.start
        $semanticName = '{0} (byte offset +0x{1:X})' -f $rangeEntry.name, $offset
    }
    if (-not $semanticName -and $names.Count -gt 0) { $semanticName = $names -join '; ' }
    $hasName = $names.Count -gt 0
    $hasSemanticName = -not [string]::IsNullOrWhiteSpace($semanticName)
    $codeReferences.Add([pscustomobject]@{
        address = $address
        j7_names = $names
        semantic_name = $semanticName
        status = if ($hasName) { 'exact-j7-address' } else { 'no-exact-j7-address' }
        resolution_status = if ($hasName) { 'J7_RECORD_OR_FLAG_NAME' } elseif ($hasSemanticName) { 'SOURCE_DERIVED_ROLE' } else { 'UNRESOLVED' }
        unresolved_reason = if ($hasName -or $hasSemanticName) { $null } else { 'No exact `.j7` label, contained record, or source-derived role has been assigned.' }
    })
}

$resourceTables = [System.Collections.Generic.List[object]]::new()
$resourceVariables = [System.Collections.Generic.List[object]]::new()
$sourceSymbolsByAddress = @{}
foreach ($symbol in $xref.symbols) {
    $address = Normalize-Address $symbol.value_hex
    if (-not $sourceSymbolsByAddress.ContainsKey($address)) {
        $sourceSymbolsByAddress[$address] = [System.Collections.Generic.List[string]]::new()
    }
    if (-not $sourceSymbolsByAddress[$address].Contains($symbol.name)) {
        $sourceSymbolsByAddress[$address].Add($symbol.name)
    }
}

function Normalize-ResourceKey([string]$Value) {
    return (($Value -replace '`', '') -replace '\s', '').ToLowerInvariant()
}

foreach ($file in Get-ChildItem $specRoot -Recurse -Filter resources.md) {
    $module = Split-Path $file.DirectoryName -Leaf
    $resourceLines = Get-Content $file.FullName -Encoding UTF8
    $roleRows = [System.Collections.Generic.List[object]]::new()
    foreach ($candidateLine in $resourceLines) {
        $candidateCells = @($candidateLine -split '\|')
        if ($candidateCells.Count -lt 6) { continue }
        $candidateKey = $candidateCells[1].Trim().Trim('`')
        $candidateRole = $candidateCells[$candidateCells.Count - 2].Trim().Trim('`')
        if ($candidateKey -and $candidateRole -and $candidateKey -notmatch '^MOD[0-9A-F]{2}_(?:TBL|VAR)\d+$' -and
            $candidateKey -match '(?:XDATA|IDATA|CODE|direct|bit-address|RAM_)') {
            $space = if ($candidateKey -match 'direct|bit-address') { 'direct' } else { 'memory' }
            $addresses = @([regex]::Matches($candidateKey, '0x([0-9A-Fa-f]{1,8})') | ForEach-Object { $_.Groups[1].Value.TrimStart('0').ToUpperInvariant() })
            $roleRows.Add([pscustomobject]@{ key = Normalize-ResourceKey $candidateKey; space = $space; addresses = $addresses; role = $candidateRole })
        }
    }
    foreach ($line in $resourceLines) {
        $cells = @($line -split '\|')
        if ($cells.Count -lt 4) { continue }
        $id = $cells[1].Trim().Trim('`')
        $location = $cells[2].Trim().Trim('`')
        # Resource ledgers do not share one table schema: some have dedicated
        # owner/contract/role columns, while compact inventories put the role
        # in the location cell or the final free-text column. Preserve that
        # distinction instead of silently dropping the latter columns.
        $payload = if ($cells.Count -gt 4) {
            @($cells[3..($cells.Count - 2)] | ForEach-Object { $_.Trim().Trim('`') } | Where-Object { $_ })
        } else { @() }
        $contractRefs = (@($payload | Where-Object { $_ -match '(?:SPEC-|output-|reset-|inject|ign-|startup|MOD\d{2})' }) -join '; ')
        $descriptionParts = @($payload | Where-Object { $_ -ne $contractRefs -and $_ -notmatch '^(?:R|W|R/W|RW|read|write|retired)$' })
        $description = $descriptionParts -join '; '
        $locationRole = $null
        if ($location -match '^(.+?)\s*\(([^()]*)\)\s*$') {
            $locationRole = $Matches[2]
        } elseif ($location -notmatch '^\s*(?:CODE|XDATA|IDATA|direct|bit-address|C509-L internal|0x)') {
            $locationRole = $location
        }
        if (-not $description -and $locationRole) { $description = $locationRole }
        if (-not $description) {
            $locationKey = Normalize-ResourceKey $location
            $roleMatch = $roleRows | Where-Object {
                $_.key.StartsWith($locationKey) -or $locationKey.StartsWith($_.key)
            } | Sort-Object { $_.key.Length } -Descending | Select-Object -First 1
            if (-not $roleMatch) {
                $space = if ($location -match 'direct|bit-address') { 'direct' } else { 'memory' }
                $locationAddresses = @([regex]::Matches($location, '0x([0-9A-Fa-f]{1,8})') | ForEach-Object { $_.Groups[1].Value.TrimStart('0').ToUpperInvariant() })
                if ($locationAddresses.Count) {
                    $matches = [System.Collections.Generic.List[object]]::new()
                    foreach ($roleRow in $roleRows) {
                        if ($roleRow.space -ne $space) { continue }
                        $allAddressesFound = $true
                        foreach ($addressToken in $locationAddresses) {
                            if ($addressToken -notin $roleRow.addresses) { $allAddressesFound = $false; break }
                        }
                        if ($allAddressesFound) { $matches.Add($roleRow) }
                    }
                    $roleMatch = $matches | Sort-Object { $_.addresses.Count } | Select-Object -First 1
                }
            }
            if ($roleMatch) { $description = $roleMatch.role }
        }
        if ($id -match '^MOD[0-9A-F]{2}_TBL\d+$') {
            $entries = [System.Collections.Generic.List[object]]::new()
            foreach ($match in [regex]::Matches($location, '0x([0-9A-Fa-f]{4,8})')) {
                $address = Normalize-Address ('0x' + $match.Groups[1].Value)
                if ($j7ByAddress.ContainsKey($address)) {
                    foreach ($entry in $j7ByAddress[$address]) {
                        if (-not @($entries | Where-Object { $_.address -eq $address -and $_.name -eq $entry.name }).Count) {
                            $entries.Add([pscustomobject]@{ address = $address; name = $entry.name; type = $entry.type; shape = $entry.shape })
                        }
                    }
                }
                if ($j7AddressEntries.ContainsKey($address)) {
                    foreach ($entry in $j7AddressEntries[$address]) {
                        if (-not @($entries | Where-Object { $_.address -eq $address -and $_.name -eq $entry.name }).Count) {
                            $entries.Add([pscustomobject]@{ address = $address; name = $entry.name; type = $entry.type; shape = $entry.shape })
                        }
                    }
                }
                $number = [Convert]::ToInt32(($address -replace '^0x', ''), 16)
                $rangeEntry = $j7Ranges | Where-Object { $_.start -le $number -and $number -lt $_.end } | Select-Object -First 1
                if ($rangeEntry -and -not @($entries | Where-Object { $_.address -eq $address -and $_.name -eq $rangeEntry.name }).Count) {
                    $entries.Add([pscustomobject]@{ address = $address; name = $rangeEntry.name; type = $rangeEntry.type; shape = 'interior-byte' })
                }
            }
            $resourceTables.Add([pscustomobject]@{
                id = $id
                module = $module
                location = $location
                contract_refs = $contractRefs
                semantic_role = $description
                j7_entries = @($entries)
                status = if ($location -eq 'retired') { 'retired' } elseif ($entries.Count) { 'exact-j7-address' } elseif ($description) { 'documented-resource-role' } else { 'needs-source-role' }
                resolution_status = if ($location -eq 'retired') { 'RETIRED' } elseif ($entries.Count) { 'EXACT_J7_NAME' } elseif ($description) { 'DOCUMENTED_ROLE' } else { 'UNRESOLVED' }
                unresolved_reason = if ($location -eq 'retired' -or $entries.Count -or $description) { $null } else { 'Resource description has no `.j7` name or semantic role; trace the owning contract in source.' }
            })
        } elseif ($id -match '^MOD[0-9A-F]{2}_VAR\d+$') {
            $addresses = [System.Collections.Generic.List[string]]::new()
            if ($location -notmatch 'bank-\d+' -and $location -match '^(?:.*\b(?:IDATA|direct)\[)') {
                foreach ($match in [regex]::Matches($location, '(?:IDATA|direct)\[\s*0x([0-9A-Fa-f]{1,2})')) {
                    $addresses.Add((Normalize-Address ('0x' + $match.Groups[1].Value)))
                }
                foreach ($match in [regex]::Matches($location, 'direct\s*0x([0-9A-Fa-f]{1,2})')) {
                    $addresses.Add((Normalize-Address ('0x' + $match.Groups[1].Value)))
                }
            }
            $names = [System.Collections.Generic.List[string]]::new()
            foreach ($address in $addresses) {
                if ($sourceSymbolsByAddress.ContainsKey($address)) {
                    foreach ($name in $sourceSymbolsByAddress[$address]) {
                        if (-not $names.Contains($name)) { $names.Add($name) }
                    }
                }
            }
            foreach ($symbol in $xref.symbols) {
                $namePattern = '(?<![A-Za-z0-9_])' + [regex]::Escape($symbol.name) + '(?![A-Za-z0-9_])'
                if ($location -match $namePattern -and -not $names.Contains($symbol.name)) {
                    $names.Add($symbol.name)
                }
            }
            $resourceVariables.Add([pscustomobject]@{
                id = $id
                module = $module
                location = $location
                contract_refs = $contractRefs
                semantic_role = $description
                source_names = @($names)
                status = if ($names.Count) { 'exact-source-address-alias' } elseif ($description) { 'documented-resource-role' } else { 'needs-source-role' }
                resolution_status = if ($names.Count) { 'EXACT_SOURCE_ALIAS' } elseif ($description) { 'DOCUMENTED_ROLE' } else { 'UNRESOLVED' }
                unresolved_reason = if ($names.Count -or $description) { $null } else { 'No exact source symbol or semantic role is listed; trace the owning contract.' }
            })
        }
    }
}

$activeResourceTables = @($resourceTables | Where-Object { $_.location -ne 'retired' })
$retiredResourceTables = @($resourceTables | Where-Object { $_.location -eq 'retired' })

$index = [pscustomobject]@{
    schema = 'openj7-j7esa-name-index/v1'
    reference = [pscustomobject]@{
        project = 'cmgt/j7esa'
        version = '0.4.9'
        commit = '8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f'
        j7_file_sha256 = $j7.files[0].sha256
        names_policy = 'Exact source labels for functions; exact .j7 display names for calibration entries; exact address aliases for runtime variables only.'
        code_address_scope = 'All module SPEC.md files plus canonical docs/spec/j7esa/heater.md and fuel-cut.md.'
    }
    summary = [pscustomobject]@{
        cfg_functions = $functionNames.Count
        functions_with_source_name = @($functionNames | Where-Object name).Count
        functions_with_ambiguous_entry_names = @($functionNames | Where-Object { $_.status -eq 'ambiguous-entry-labels' }).Count
        spec_code_addresses = $codeReferences.Count
        spec_code_addresses_with_j7_name = @($codeReferences | Where-Object { @($_.j7_names | Where-Object { $_ }).Count -gt 0 }).Count
        spec_code_addresses_with_semantic_role = @($codeReferences | Where-Object { $_.resolution_status -eq 'SOURCE_DERIVED_ROLE' }).Count
        spec_code_addresses_unresolved = @($codeReferences | Where-Object { $_.resolution_status -eq 'UNRESOLVED' }).Count
        resource_table_ids = $resourceTables.Count
        resource_tables_with_j7_name = @($resourceTables | Where-Object { @($_.j7_entries | Where-Object { $_.name }).Count -gt 0 }).Count
        resource_tables_with_semantic_role = @($resourceTables | Where-Object { $_.resolution_status -eq 'DOCUMENTED_ROLE' }).Count
        resource_tables_unresolved = @($resourceTables | Where-Object { $_.resolution_status -eq 'UNRESOLVED' }).Count
        active_resource_table_ids = $activeResourceTables.Count
        active_resource_tables_with_j7_name = @($activeResourceTables | Where-Object { @($_.j7_entries | Where-Object { $_.name }).Count -gt 0 }).Count
        active_resource_tables_with_semantic_role = @($activeResourceTables | Where-Object { $_.resolution_status -eq 'DOCUMENTED_ROLE' }).Count
        active_resource_tables_unresolved = @($activeResourceTables | Where-Object { $_.resolution_status -eq 'UNRESOLVED' }).Count
        retired_resource_table_ids = $retiredResourceTables.Count
        resource_variable_ids = $resourceVariables.Count
        resource_variable_unique_ids = @($resourceVariables | Select-Object -ExpandProperty id -Unique).Count
        resource_variable_duplicate_id_groups = @($resourceVariables | Group-Object id | Where-Object { $_.Count -gt 1 }).Count
        resource_variables_with_source_alias = @($resourceVariables | Where-Object { @($_.source_names | Where-Object { $_ }).Count -gt 0 }).Count
        resource_variables_with_semantic_role = @($resourceVariables | Where-Object { $_.resolution_status -eq 'DOCUMENTED_ROLE' }).Count
        resource_variables_unresolved = @($resourceVariables | Where-Object { $_.resolution_status -eq 'UNRESOLVED' }).Count
    }
    functions = @($functionNames)
    code_references = @($codeReferences)
    resource_tables = @($resourceTables)
    resource_variables = @($resourceVariables)
}

$jsonPath = Join-Path $generated 'j7esa-name-index.json'
$mdPath = Join-Path $specRoot 'j7esa\name-crosswalk.md'
[System.IO.File]::WriteAllText($jsonPath, ($index | ConvertTo-Json -Depth 16), $utf8)

$md = [System.Collections.Generic.List[string]]::new()
$md.Add('# J7ESA names: contract crosswalk')
$md.Add('')
$md.Add('Reference: cmgt/j7esa v0.4.9, commit `8d9a1a6e71368e6c3dc0a478d62a273d9e0d984f`; `.j7` SHA-256 `' + $j7.files[0].sha256 + '`.')
$md.Add('Function names come from source labels at exact CFG entry addresses. Ambiguous entry aliases are retained. Exact `.j7` labels, configuration-bit labels, exact source aliases, and documented resource-ledger roles are reported separately; a documented role is not presented as a `.j7` display name or source symbol.')
$md.Add('CODE-address cohort includes all module `SPEC.md` files plus canonical `docs/spec/j7esa/heater.md` and `fuel-cut.md`; this avoids dropping addresses when a J7ESA contract is maintained outside a module `SPEC.md`.')
$md.Add('')
$md.Add('Summary: functions ' + $index.summary.functions_with_source_name + '/' + $index.summary.cfg_functions + '; CODE references with `.j7` names ' + $index.summary.spec_code_addresses_with_j7_name + '/' + $index.summary.spec_code_addresses + '; active tables with `.j7` names ' + $index.summary.active_resource_tables_with_j7_name + '/' + $index.summary.active_resource_table_ids + '; active tables with documented roles ' + $index.summary.active_resource_tables_with_semantic_role + '; retired IDs ' + $index.summary.retired_resource_table_ids + '; variables with exact source aliases ' + $index.summary.resource_variables_with_source_alias + '/' + $index.summary.resource_variable_ids + '; variables with documented roles ' + $index.summary.resource_variables_with_semantic_role + '; resource rows / unique variable IDs ' + $index.summary.resource_variable_ids + '/' + $index.summary.resource_variable_unique_ids + ' (' + $index.summary.resource_variable_duplicate_id_groups + ' shared ID group).')
$md.Add('Remaining unassigned names: CODE ' + $index.summary.spec_code_addresses_unresolved + ', active tables ' + $index.summary.active_resource_tables_unresolved + ', variables ' + $index.summary.resource_variables_unresolved + '. These counts now include backtick-quoted resource IDs. Of the source-named functions, ' + ($index.summary.cfg_functions - $index.summary.functions_with_ambiguous_entry_names) + ' have one preferred label and ' + $index.summary.functions_with_ambiguous_entry_names + ' retain ambiguous entry aliases.')
$md.Add('')
$md.Add('## Functions: CFG ID -> source name')
$md.Add('')
$md.Add('| CFG ID | Entry | Preferred source name | All entry labels | Method |')
$md.Add('|---|---:|---|---|---|')
foreach ($function in $functionNames) {
    $name = if ($function.name) { $function.name } else { 'no name established' }
    $aliases = if ($function.aliases.Count) { $function.aliases -join ' / ' } else { 'none' }
    $md.Add('| `' + $function.id + '` | `' + $function.entry + '` | `' + $name + '` | `' + $aliases + '` | ' + $function.status + ' |')
}
$md.Add('')
$md.Add('## Table resources: ID -> address -> exact `.j7` name')
$md.Add('')
$md.Add('| Resource | Module | Address/description | Resolution / `.j7` label |')
$md.Add('|---|---|---|---|')
foreach ($table in $resourceTables) {
    $names = if ($table.location -eq 'retired') { 'RETIRED ' + $emdash + ' excluded from active calibration resources' } elseif ($table.j7_entries.Count) { @($table.j7_entries | ForEach-Object { $_.name + ' (' + $_.address + ')' }) -join '; ' } elseif ($table.semantic_role) { 'Documented role (not a `.j7` label): ' + $table.semantic_role } else { 'UNRESOLVED ' + $emdash + ' source role still needs tracing (' + $table.contract_refs + ')' }
    $location = ([string]$table.location).Replace('`', '').Replace('|', '\|')
    $names = $names.Replace('|', '\|')
    $md.Add('| `' + $table.id + '` | ' + $table.module + ' | ' + $location + ' | ' + $names + ' |')
}
$md.Add('')
$md.Add('## SPEC CODE addresses and dispositions')
$md.Add('')
$md.Add('| CODE address | `.j7` label | Source-derived role / disposition |')
$md.Add('|---:|---|---|')
foreach ($reference in $codeReferences) {
    $names = (@($reference.j7_names | ForEach-Object { ([string]$_).Replace('|', '\|') }) -join '; ')
    $semantic = ([string]$reference.semantic_name).Replace('|', '\|')
    $md.Add('| `' + $reference.address + '` | ' + $names + ' | ' + $semantic + ' |')
}
$md.Add('')
$md.Add('## Variables: exact source aliases and documented semantic roles')
$md.Add('')
$md.Add('| Resource | Module | Address/object | Resolution / source alias |')
$md.Add('|---|---|---|---|')
foreach ($variable in $resourceVariables) {
    $names = if ($variable.source_names.Count) { $variable.source_names -join '; ' } elseif ($variable.semantic_role) { 'Documented role (not a source symbol): ' + $variable.semantic_role } else { 'UNRESOLVED ' + $emdash + ' trace required for ' + $variable.contract_refs }
    $location = ([string]$variable.location).Replace('`', '').Replace('|', '\|')
    $names = $names.Replace('|', '\|')
    $md.Add('| `' + $variable.id + '` | ' + $variable.module + ' | ' + $location + ' | ' + $names + ' |')
}
[System.IO.File]::WriteAllText($mdPath, ($md -join "`r`n") + "`r`n", $utf8)

# Normative CHM entries show original names alongside internal IDs.
$functionMap = @{}
foreach ($function in $functionNames) {
    if ($function.name) { $functionMap[$function.id] = $function.name }
}
if (-not $CrosswalkOnly) {
    $changed = 0
    $unmapped = [System.Collections.Generic.List[string]]::new()
    $frontmatterPattern = '(?m)^reference_name:[^\r\n]*(?<newline>\r?\n)(?<openline>openj7_name:[ \t]*(?<id>MOD00_FN[0-9A-F]+)[ \t]*\r?)$'
    foreach ($file in Get-ChildItem $specRoot -Recurse -Filter SPEC.md) {
        $text = Get-Content $file.FullName -Raw -Encoding UTF8
        $newText = [regex]::Replace($text, $frontmatterPattern, [System.Text.RegularExpressions.MatchEvaluator]{
            param($match)
            $precedingText = $text.Substring(0, $match.Index)
            $sourceFileFields = [regex]::Matches($precedingText, '(?m)^source_file:[ \t]*(?<value>[^\r\n]+)[ \t]*$')
            $sourceFileField = if ($sourceFileFields.Count) { $sourceFileFields[$sourceFileFields.Count - 1] } else { $null }
            if ($sourceFileField.Success -and $sourceFileField.Groups['value'].Value.Trim() -eq 'null') {
                return $match.Value
            }
            $id = $match.Groups['id'].Value
            if (-not $functionMap.ContainsKey($id)) { $unmapped.Add($id); return $match.Value }
            $replacement = 'reference_name: ' + $functionMap[$id] + $match.Groups['newline'].Value + $match.Groups['openline'].Value
            if ($match.Value -cne $replacement) { $script:changed++ }
            return $replacement
        })
        if ($newText -cne $text) { [System.IO.File]::WriteAllText($file.FullName, $newText, $utf8) }
    }
}

'Functions named: {0}/{1}; ambiguous: {2}; crosswalk-only: {3}' -f `
    $index.summary.functions_with_source_name, $index.summary.cfg_functions,
    $index.summary.functions_with_ambiguous_entry_names, [bool]$CrosswalkOnly
'SPEC .j7 addresses named: {0}/{1}; resource tables named: {2}/{3}; variables with source alias: {4}/{5}' -f `
    $index.summary.spec_code_addresses_with_j7_name, $index.summary.spec_code_addresses,
    $index.summary.resource_tables_with_j7_name, $index.summary.resource_table_ids,
    $index.summary.resource_variables_with_source_alias, $index.summary.resource_variable_ids
if (-not $CrosswalkOnly -and $unmapped.Count) { 'Unmapped frontmatter IDs: ' + (($unmapped | Sort-Object -Unique) -join ', ') }
