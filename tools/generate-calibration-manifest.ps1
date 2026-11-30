param(
    [Parameter(Mandatory = $true)]
    [string]$ListingPath,

    [Parameter(Mandatory = $true)]
    [string]$BinPath,

    [Parameter(Mandatory = $true)]
    [string]$Target,

    [Parameter(Mandatory = $true)]
    [string]$OutputPath,

    [string]$ValidatorPath = (Join-Path $PSScriptRoot 'validate-calibration-manifest.ps1')
)

$ErrorActionPreference = 'Stop'

function ConvertFrom-AssemblerArguments([string]$Text, [string]$Context) {
    $result = [System.Collections.Generic.List[string]]::new()
    $start = 0
    $angleDepth = 0
    $quote = [char]0
    for ($index = 0; $index -lt $Text.Length; $index++) {
        $character = $Text[$index]
        if ($quote -ne [char]0) {
            if ($character -eq $quote) {
                $quote = [char]0
            }
            continue
        }
        if ($character -eq [char]39 -or $character -eq [char]34) {
            $quote = $character
        }
        elseif ($character -eq '<') {
            $angleDepth++
        }
        elseif ($character -eq '>') {
            $angleDepth--
            if ($angleDepth -lt 0) {
                throw "Unbalanced angle brackets in $Context."
            }
        }
        elseif ($character -eq ',' -and $angleDepth -eq 0) {
            $result.Add($Text.Substring($start, $index - $start).Trim())
            $start = $index + 1
        }
    }
    if ($quote -ne [char]0 -or $angleDepth -ne 0) {
        throw "Unterminated quote or angle bracket in ${Context}: '$Text'."
    }
    $result.Add($Text.Substring($start).Trim())
    return ,$result.ToArray()
}

function ConvertFrom-AssemblerLiteral([string]$Value, [string]$Context) {
    $literal = $Value.Trim()
    if ($literal.Length -ge 2 -and $literal[0] -eq '<' -and $literal[$literal.Length - 1] -eq '>') {
        $literal = $literal.Substring(1, $literal.Length - 2).Trim()
    }
    if ($literal.Length -ge 2 -and
        (($literal[0] -eq [char]39 -and $literal[$literal.Length - 1] -eq [char]39) -or
         ($literal[0] -eq [char]34 -and $literal[$literal.Length - 1] -eq [char]34))) {
        $literal = $literal.Substring(1, $literal.Length - 2)
    }
    if ([string]::IsNullOrWhiteSpace($literal)) {
        throw "$Context must not be empty."
    }
    return $literal
}

function ConvertFrom-Scale([string]$Value, [string]$Context) {
    $text = ConvertFrom-AssemblerLiteral $Value $Context
    $number = 0.0
    if (-not [double]::TryParse(
        $text,
        [Globalization.NumberStyles]::Float,
        [Globalization.CultureInfo]::InvariantCulture,
        [ref]$number) -or [double]::IsNaN($number) -or [double]::IsInfinity($number)) {
        throw "$Context must be a finite number."
    }
    return $number
}

function Get-ListingText([string]$Path) {
    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        return [System.Text.Encoding]::UTF8.GetString($bytes, 3, $bytes.Length - 3)
    }
    if ($bytes.Length -ge 2 -and $bytes[0] -eq 0xFF -and $bytes[1] -eq 0xFE) {
        return [System.Text.Encoding]::Unicode.GetString($bytes, 2, $bytes.Length - 2)
    }
    return [System.Text.Encoding]::GetEncoding(1251).GetString($bytes)
}

function Get-CalibrationInvocations([string[]]$Lines) {
    $axes = [System.Collections.Generic.List[object]]::new()
    $maps = [System.Collections.Generic.List[object]]::new()
    for ($lineIndex = 0; $lineIndex -lt $Lines.Length; $lineIndex++) {
        $line = $Lines[$lineIndex]
        if ($line -match '\bOPENJ7_AXIS\s+(.+?)\s*$') {
            $kind = 'AXIS'
            $argumentsText = $Matches[1]
        }
        elseif ($line -match '\bOPENJ7_MAP1D\s+(.+?)\s*$') {
            $kind = '1D'
            $argumentsText = $Matches[1]
        }
        elseif ($line -match '\bOPENJ7_MAP2D\s+(.+?)\s*$') {
            $kind = '2D'
            $argumentsText = $Matches[1]
        }
        else {
            continue
        }
        $argumentsText = ($argumentsText -split '\s*;\s*', 2)[0].Trim()
        if ($argumentsText -match '^MACRO\b') { continue }
        $arguments = ConvertFrom-AssemblerArguments $argumentsText "listing line $($lineIndex + 1)"
        $expectedCount = switch ($kind) { 'AXIS' { 8 } '1D' { 11 } '2D' { 12 } }
        if ($arguments.Count -ne $expectedCount) {
            throw "OPENJ7_$kind on listing line $($lineIndex + 1) has $($arguments.Count) arguments; expected ${expectedCount}: '$argumentsText'."
        }
        $entry = [pscustomobject]@{
            Kind = $kind
            Arguments = $arguments
            ListingLine = $lineIndex + 1
        }
        if ($kind -eq 'AXIS') { $axes.Add($entry) }
        else { $maps.Add($entry) }
    }
    return [pscustomobject]@{ Axes = $axes.ToArray(); Maps = $maps.ToArray() }
}

function Get-AssemblerSymbols([string[]]$Lines) {
    $symbols = @{}
    $inSymbolTable = $false
    foreach ($line in $Lines) {
        if ($line -match '^\s*SYMBOL\s+TYPE\s+VALUE\s+LINE\s*$') {
            $inSymbolTable = $true
            continue
        }
        if (-not $inSymbolTable) { continue }
        if ($line -match '^\s*([A-Za-z_.$?][A-Za-z0-9_.$?]*)\s+CODE\s+([0-9A-Fa-f]{4})\s+\d+\s*$') {
            $key = $Matches[1].ToUpperInvariant()
            if ($symbols.ContainsKey($key)) {
                throw "Assembler symbol '$($Matches[1])' is duplicated in the listing symbol table."
            }
            $symbols[$key] = [Convert]::ToInt32($Matches[2], 16)
        }
        elseif ($line -match '^\s*XREF\s+SYMBOL') {
            break
        }
    }
    return $symbols
}

function Get-SymbolAddress($Symbols, [string]$Name, [string]$MapId, [string]$Role) {
    $key = (ConvertFrom-AssemblerLiteral $Name "Map '$MapId' $Role label").ToUpperInvariant()
    if (-not $Symbols.ContainsKey($key)) {
        throw "Map '$MapId' $Role label '$key' was not found in the ASEM51 symbol table."
    }
    return [int64]$Symbols[$key]
}

function Get-CellWidth([string]$Storage, [string]$Context) {
    switch ($Storage.ToLowerInvariant()) {
        { $_ -in @('u8', 'i8') } { return 1 }
        { $_ -in @('u16le', 'u16be', 'i16le', 'i16be') } { return 2 }
        default { throw "$Context uses unsupported storage '$Storage'." }
    }
}

function Read-AxisValues([byte[]]$BinBytes, [int64]$Address, [int]$Count,
    [string]$Storage, [double]$Scale, [double]$Offset, [string]$Context) {
    $cellWidth = Get-CellWidth $Storage $Context
    $values = [System.Collections.Generic.List[double]]::new()
    for ($index = 0; $index -lt $Count; $index++) {
        $cellAddress = $Address + ($index * $cellWidth)
        if ($cellAddress + $cellWidth -gt $BinBytes.Length) {
            throw "$Context extends past the BIN boundary."
        }
        if ($cellWidth -eq 1) {
            $raw = [int]$BinBytes[[int]$cellAddress]
        }
        elseif ($Storage.EndsWith('le')) {
            $raw = [int]$BinBytes[[int]$cellAddress] +
                ([int]$BinBytes[[int]($cellAddress + 1)] * 256)
        }
        else {
            $raw = ([int]$BinBytes[[int]$cellAddress] * 256) +
                [int]$BinBytes[[int]($cellAddress + 1)]
        }
        if ($Storage.StartsWith('i') -and $raw -ge (1 -shl (8 * $cellWidth - 1))) {
            $raw -= (1 -shl (8 * $cellWidth))
        }
        $values.Add(($raw * $Scale) + $Offset)
    }
    for ($index = 1; $index -lt $values.Count; $index++) {
        if ($values[$index] -le $values[$index - 1]) {
            throw "$Context values must be strictly increasing."
        }
    }
    return ,$values.ToArray()
}

try {
    $listingFullPath = (Resolve-Path -LiteralPath $ListingPath).Path
    $binFullPath = (Resolve-Path -LiteralPath $BinPath).Path
    if ([string]::IsNullOrWhiteSpace($Target)) { throw 'Target must not be empty.' }
    $listingText = Get-ListingText $listingFullPath
    $lines = $listingText -split "`r?`n"
    $declarations = Get-CalibrationInvocations $lines
    $invocations = @($declarations.Maps)
    if ($invocations.Count -eq 0) {
        throw 'The ASEM51 listing contains no OPENJ7_MAP1D or OPENJ7_MAP2D declarations.'
    }
    $symbols = Get-AssemblerSymbols $lines
    $binBytes = [System.IO.File]::ReadAllBytes($binFullPath)
    $axes = @{}
    foreach ($axisDeclaration in @($declarations.Axes)) {
        $axisArgs = $axisDeclaration.Arguments
        $axisId = ConvertFrom-AssemblerLiteral $axisArgs[0] 'Axis id'
        if ($axisId -notmatch '^[A-Za-z0-9_.-]+$' -or $axes.ContainsKey($axisId)) {
            throw "Axis id is invalid or duplicated: '$axisId'."
        }
        $axisStart = Get-SymbolAddress $symbols $axisArgs[1] $axisId 'start'
        $axisEnd = Get-SymbolAddress $symbols $axisArgs[2] $axisId 'end'
        $axisLabel = ConvertFrom-AssemblerLiteral $axisArgs[3] "Axis '$axisId' label"
        $axisUnit = ConvertFrom-AssemblerLiteral $axisArgs[4] "Axis '$axisId' unit"
        $axisStorage = (ConvertFrom-AssemblerLiteral $axisArgs[5] "Axis '$axisId' storage").ToLowerInvariant()
        $axisScale = ConvertFrom-Scale $axisArgs[6] "Axis '$axisId' scale"
        $axisOffset = ConvertFrom-Scale $axisArgs[7] "Axis '$axisId' offset"
        $axisCellWidth = Get-CellWidth $axisStorage "Axis '$axisId'"
        $axisBytes = $axisEnd - $axisStart
        if ($axisBytes -le 0 -or ($axisBytes % $axisCellWidth) -ne 0) {
            throw "Axis '$axisId' has an empty or misaligned symbol range."
        }
        $axisCount = [int]($axisBytes / $axisCellWidth)
        $axisValues = Read-AxisValues $binBytes $axisStart $axisCount `
            $axisStorage $axisScale $axisOffset "Axis '$axisId'"
        $axes[$axisId] = [pscustomobject]@{
            Label = $axisLabel
            Unit = $axisUnit
            Values = @($axisValues)
        }
    }
    $seenIds = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $maps = [System.Collections.Generic.List[object]]::new()

    foreach ($invocation in $invocations) {
        $args = $invocation.Arguments
        $id = ConvertFrom-AssemblerLiteral $args[0] 'Map id'
        if ($id -notmatch '^[A-Za-z0-9_.-]+$' -or -not $seenIds.Add($id)) {
            throw "Map id is invalid or duplicated: '$id'."
        }
        $start = Get-SymbolAddress $symbols $args[1] $id 'start'
        $end = Get-SymbolAddress $symbols $args[2] $id 'end'
        if ($end -le $start) { throw "Map '$id' has an empty or reversed symbol range." }

        $label = ConvertFrom-AssemblerLiteral $args[3] "Map '$id' label"
        $treePath = ConvertFrom-AssemblerLiteral $args[4] "Map '$id' tree path"
        $storage = (ConvertFrom-AssemblerLiteral $args[5] "Map '$id' storage").ToLowerInvariant()
        $xAxisId = ConvertFrom-AssemblerLiteral $args[6] "Map '$id' X axis id"
        if (-not $axes.ContainsKey($xAxisId)) { throw "Map '$id' references unknown X axis '$xAxisId'." }
        $xAxisDefinition = $axes[$xAxisId]
        $xAxis = [pscustomobject]@{
            label = $xAxisDefinition.Label
            unit = $xAxisDefinition.Unit
            values = @($xAxisDefinition.Values)
        }
        if ($invocation.Kind -eq '1D') {
            $yAxis = [pscustomobject]@{ label = 'Index'; unit = 'index'; values = @(0) }
            $rows = 1
            $valueUnitIndex = 7
            $overlayIndex = 10
        }
        else {
            $yAxisId = ConvertFrom-AssemblerLiteral $args[7] "Map '$id' Y axis id"
            if (-not $axes.ContainsKey($yAxisId)) { throw "Map '$id' references unknown Y axis '$yAxisId'." }
            $yAxisDefinition = $axes[$yAxisId]
            $yAxis = [pscustomobject]@{
                label = $yAxisDefinition.Label
                unit = $yAxisDefinition.Unit
                values = @($yAxisDefinition.Values)
            }
            $valueUnitIndex = 8
            $overlayIndex = 11
        }
        $scaleIndex = $valueUnitIndex + 1
        $offsetIndex = $valueUnitIndex + 2
        $valueUnit = ConvertFrom-AssemblerLiteral $args[$valueUnitIndex] "Map '$id' value unit"
        $scale = ConvertFrom-Scale $args[$scaleIndex] "Map '$id' scale"
        $offset = ConvertFrom-Scale $args[$offsetIndex] "Map '$id' offset"
        $overlayGroup = ConvertFrom-AssemblerLiteral $args[$overlayIndex] "Map '$id' overlay group" 
        if ($overlayGroup -eq '-') { $overlayGroup = '' }
        if ($invocation.Kind -eq '2D') {
            $rows = $yAxis.values.Count
        }
        $columns = $xAxis.values.Count
        $cellBytes = Get-CellWidth $storage "Map '$id'"
        $expectedBytes = [int64]$columns * [int64]$rows * [int64]$cellBytes
        if (($end - $start) -ne $expectedBytes) {
            throw "Map '$id' symbol range has $($end - $start) bytes; dimensions and storage require $expectedBytes."
        }

        $map = [pscustomobject]@{
            id = $id
            label = $label
            tree_path = $treePath
            address = ('0x{0:X}' -f $start)
            storage = $storage
            dimensions = [pscustomobject]@{ x = $columns; y = $rows }
            axes = [pscustomobject]@{ x = $xAxis; y = $yAxis }
            value = [pscustomobject]@{ unit = $valueUnit; scale = $scale; offset = $offset }
        }
        if (-not [string]::IsNullOrWhiteSpace($overlayGroup)) {
            $map | Add-Member -NotePropertyName overlay_group -NotePropertyValue $overlayGroup
        }
        $maps.Add($map)
    }

    $binInfo = Get-Item -LiteralPath $binFullPath
    $manifest = [pscustomobject]@{
        schema_version = 1
        target = $Target
        binary = [pscustomobject]@{
            expected_size = [int64]$binInfo.Length
            sha256 = (Get-FileHash -LiteralPath $binFullPath -Algorithm SHA256).Hash
        }
        maps = @($maps.ToArray())
    }
    $outputFullPath = [System.IO.Path]::GetFullPath($OutputPath)
    $outputDirectory = [System.IO.Path]::GetDirectoryName($outputFullPath)
    if (-not [System.IO.Directory]::Exists($outputDirectory)) {
        $null = [System.IO.Directory]::CreateDirectory($outputDirectory)
    }
    $utf8 = [System.Text.UTF8Encoding]::new($false, $true)
    $json = ConvertTo-Json -InputObject $manifest -Depth 16
    [System.IO.File]::WriteAllText($outputFullPath, $json + [Environment]::NewLine, $utf8)

    $enginePath = (Get-Process -Id $PID).Path
    $validatorOutput = & $enginePath -NoProfile -ExecutionPolicy Bypass -File $ValidatorPath `
        -ManifestPath $outputFullPath -BinPath $binFullPath 2>&1
    $validatorExitCode = $LASTEXITCODE
    if ($validatorExitCode -ne 0) {
        throw "Generated manifest did not pass validation: $($validatorOutput -join ' ')"
    }
    $validatorOutput | ForEach-Object { $_ }
    'Generated manifest: {0}' -f $outputFullPath
    exit 0
}
catch {
    [Console]::Error.WriteLine("Manifest generation failed: {0}" -f $_.Exception.Message)
    exit 1
}
