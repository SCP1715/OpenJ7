param(
    [Parameter(Mandatory = $true)]
    [string]$ManifestPath,

    [Parameter(Mandatory = $true)]
    [string]$BinPath,

    [Parameter(Mandatory = $true)]
    [string]$OutputPath,

    [Parameter(Mandatory = $true)]
    [long]$AddressBase,

    [string]$ValidatorPath = (Join-Path $PSScriptRoot 'validate-calibration-manifest.ps1')
)

$ErrorActionPreference = 'Stop'

function Format-Number([double]$Value) {
    return $Value.ToString('G17', [Globalization.CultureInfo]::InvariantCulture)
}

function ConvertTo-A2lQuoted([string]$Value) {
    if ($Value.Contains("`r") -or $Value.Contains("`n")) {
        throw 'A2L string values must not contain line breaks.'
    }
    return '"' + $Value.Replace('\', '\\').Replace('"', '\"') + '"'
}

function ConvertTo-A2lIdentifier([string]$Value, [string]$Prefix) {
    $identifier = [regex]::Replace($Value, '[^A-Za-z0-9_]', '_')
    if ($identifier -notmatch '^[A-Za-z_]') { $identifier = "${Prefix}_$identifier" }
    if ($identifier.Length -gt 100) { $identifier = $identifier.Substring(0, 100) }
    return $identifier
}

function Get-Storage([string]$Storage) {
    switch ($Storage.ToLowerInvariant()) {
        'u8' { return @{ DataType = 'UBYTE'; Width = 1; Signed = $false; Endian = $null; Min = 0; Max = 255 } }
        'i8' { return @{ DataType = 'SBYTE'; Width = 1; Signed = $true; Endian = $null; Min = -128; Max = 127 } }
        'u16le' { return @{ DataType = 'UWORD'; Width = 2; Signed = $false; Endian = 'LITTLE_ENDIAN'; Min = 0; Max = 65535 } }
        'u16be' { return @{ DataType = 'UWORD'; Width = 2; Signed = $false; Endian = 'BIG_ENDIAN'; Min = 0; Max = 65535 } }
        'i16le' { return @{ DataType = 'SWORD'; Width = 2; Signed = $true; Endian = 'LITTLE_ENDIAN'; Min = -32768; Max = 32767 } }
        'i16be' { return @{ DataType = 'SWORD'; Width = 2; Signed = $true; Endian = 'BIG_ENDIAN'; Min = -32768; Max = 32767 } }
        default { throw "Unsupported A2L storage '$Storage'." }
    }
}

function Add-AxisDescriptor([System.Collections.Generic.List[string]]$Lines,
    $Axis, [int]$Count) {
    $values = @($Axis.values | ForEach-Object { Format-Number ([double]$_) })
    $minimum = [double]$Axis.values[0]
    $maximum = [double]$Axis.values[$Count - 1]
    $Lines.Add("      /begin AXIS_DESCR FIX_AXIS NO_INPUT_QUANTITY CM_IDENTITY $Count $(Format-Number $minimum) $(Format-Number $maximum)")
    $Lines.Add("        PHYS_UNIT $(ConvertTo-A2lQuoted ([string]$Axis.unit))")
    $Lines.Add('        /begin ANNOTATION')
    $Lines.Add('          /begin ANNOTATION_TEXT')
    $Lines.Add("            $(ConvertTo-A2lQuoted ([string]$Axis.label))")
    $Lines.Add('          /end ANNOTATION_TEXT')
    $Lines.Add('        /end ANNOTATION')
    $Lines.Add('        /begin FIX_AXIS_PAR_LIST')
    $Lines.Add("          $($values -join ' ')")
    $Lines.Add('        /end FIX_AXIS_PAR_LIST')
    $Lines.Add('      /end AXIS_DESCR')
}

try {
    $manifestFullPath = (Resolve-Path -LiteralPath $ManifestPath).Path
    $binFullPath = (Resolve-Path -LiteralPath $BinPath).Path
    $utf8Strict = [System.Text.UTF8Encoding]::new($false, $true)
    $manifest = ConvertFrom-Json -InputObject $utf8Strict.GetString(
        [System.IO.File]::ReadAllBytes($manifestFullPath))
    $validatorOutput = & (Get-Process -Id $PID).Path -NoProfile `
        -ExecutionPolicy Bypass -File $ValidatorPath `
        -ManifestPath $manifestFullPath -BinPath $binFullPath 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Manifest validation failed: $($validatorOutput -join ' ')"
    }
    if ($null -eq $manifest.binary.expected_size -or
        [string]::IsNullOrWhiteSpace([string]$manifest.binary.sha256)) {
        throw 'A2L export requires BIN expected_size and SHA-256 in the manifest.'
    }

    $bin = [System.IO.File]::ReadAllBytes($binFullPath)
    $moduleName = ConvertTo-A2lIdentifier ([string]$manifest.target) 'OpenJ7'
    $projectName = "OpenJ7_$moduleName"
    $names = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase)
    $null = $names.Add($moduleName)
    $null = $names.Add('CM_IDENTITY')
    $storageDefinitions = @{}
    $wideEndians = [System.Collections.Generic.HashSet[string]]::new()
    foreach ($map in @($manifest.maps)) {
        $mapName = ConvertTo-A2lIdentifier ([string]$map.id) 'MAP'
        if (-not $names.Add($mapName)) { throw "A2L identifier collision: '$mapName'." }
        $conversionName = "CM_$mapName"
        if (-not $names.Add($conversionName)) { throw "A2L identifier collision: '$conversionName'." }
        $storage = Get-Storage ([string]$map.storage)
        if ($null -ne $storage.Endian) { $null = $wideEndians.Add($storage.Endian) }
        $storageDefinitions[[string]$map.storage] = $storage
    }
    foreach ($storageName in @($storageDefinitions.Keys)) {
        $recordName = "RL_$(ConvertTo-A2lIdentifier $storageName 'CELL')"
        if (-not $names.Add($recordName)) { throw "A2L identifier collision: '$recordName'." }
    }
    if ($wideEndians.Count -gt 1) {
        throw 'A2L MOD_COMMON has one byte order; mixed 16-bit endian maps are not supported in one module.'
    }
    $byteOrder = 'MSB_FIRST'
    if ($wideEndians.Contains('LITTLE_ENDIAN')) { $byteOrder = 'MSB_LAST' }
    if ($AddressBase -lt 0 -or $AddressBase -gt [uint32]::MaxValue) {
        throw 'AddressBase must be within the 32-bit ECU address space.'
    }

    $lines = [System.Collections.Generic.List[string]]::new()
    $lines.Add('/* OPENJ7_IMAGE')
    $lines.Add("   BIN_SIZE=$($manifest.binary.expected_size)")
    $lines.Add("   BIN_SHA256=$(([string]$manifest.binary.sha256).ToUpperInvariant())")
    $lines.Add(('   ADDRESS_BASE=0x{0:X}' -f $AddressBase))
    $lines.Add('*/')
    $lines.Add('ASAP2_VERSION 1 71')
    $lines.Add('A2ML_VERSION 1 71')
    $lines.Add("/begin PROJECT $projectName $(ConvertTo-A2lQuoted ([string]$manifest.target))")
    $lines.Add('  /begin HEADER "Generated by OpenJ7; calibration addresses are BIN offsets plus ADDRESS_BASE."')
    $lines.Add('    VERSION "1"')
    $lines.Add('  /end HEADER')
    $lines.Add("  /begin MODULE $moduleName $(ConvertTo-A2lQuoted ([string]$manifest.target))")
    $lines.Add('    /begin MOD_COMMON ""')
    $lines.Add('      DEPOSIT ABSOLUTE')
    $lines.Add("      BYTE_ORDER $byteOrder")
    $lines.Add('      ALIGNMENT_BYTE 1')
    $lines.Add('      ALIGNMENT_WORD 2')
    $lines.Add('      ALIGNMENT_LONG 4')
    $lines.Add('      ALIGNMENT_FLOAT32_IEEE 4')
    $lines.Add('    /end MOD_COMMON')
    $lines.Add('    /begin COMPU_METHOD CM_IDENTITY "Identity conversion" IDENTICAL "%12.5" ""')
    $lines.Add('    /end COMPU_METHOD')

    foreach ($storageName in @($storageDefinitions.Keys | Sort-Object)) {
        $storage = $storageDefinitions[$storageName]
        $recordName = "RL_$(ConvertTo-A2lIdentifier $storageName 'CELL')"
        $lines.Add("    /begin RECORD_LAYOUT $recordName")
        $lines.Add("      FNC_VALUES 1 $($storage.DataType) ROW_DIR DIRECT")
        $lines.Add("    /end RECORD_LAYOUT")
    }

    foreach ($map in @($manifest.maps)) {
        $mapName = ConvertTo-A2lIdentifier ([string]$map.id) 'MAP'
        $storage = Get-Storage ([string]$map.storage)
        $recordName = "RL_$(ConvertTo-A2lIdentifier ([string]$map.storage) 'CELL')"
        $conversionName = "CM_$mapName"
        $scale = [double]$map.value.scale
        $offset = [double]$map.value.offset
        $physicalA = $storage.Min * $scale + $offset
        $physicalB = $storage.Max * $scale + $offset
        $lower = [Math]::Min($physicalA, $physicalB)
        $upper = [Math]::Max($physicalA, $physicalB)
        $address = [long]$AddressBase + [Convert]::ToInt64(
            [regex]::Replace([string]$map.address, '^0[xX]', ''), 16)
        $rowBytes = [int64]$map.dimensions.x * $storage.Width
        $rowStride = if ($null -eq $map.row_stride_bytes) {
            $rowBytes
        }
        else { [int64]$map.row_stride_bytes }
        if ($rowStride -ne $rowBytes) {
            throw "Map '$($map.id)' uses a padded row stride, which this A2L record layout does not encode."
        }
        $mapBytes = $rowStride * [int64]$map.dimensions.y
        if ($address + $mapBytes - 1 -gt [uint32]::MaxValue) {
            throw "Map '$($map.id)' exceeds the 32-bit ECU address space after applying AddressBase."
        }
        $lines.Add(('    /begin COMPU_METHOD {0} {1} RAT_FUNC "%0.15g" {2}' -f `
            $conversionName, (ConvertTo-A2lQuoted ([string]$map.label)), `
            (ConvertTo-A2lQuoted ([string]$map.value.unit))))
        # ASAP2 RAT_FUNC maps physical values back to internal/raw values.
        $lines.Add("      COEFFS 0 $(Format-Number (1.0 / $scale)) $(Format-Number (-$offset / $scale)) 0 0 1")
        $lines.Add('    /end COMPU_METHOD')

        $dimensions = $map.dimensions
        $xCount = [int]$dimensions.x
        $yCount = [int]$dimensions.y
        $kind = if ($yCount -eq 1) { 'CURVE' } else { 'MAP' }
        $lines.Add("    /begin CHARACTERISTIC $mapName $(ConvertTo-A2lQuoted ([string]$map.label)) $kind 0x$($address.ToString('X')) $recordName 0 $conversionName $(Format-Number $lower) $(Format-Number $upper)")
        Add-AxisDescriptor $lines $map.axes.x $xCount
        if ($kind -eq 'MAP') {
            Add-AxisDescriptor $lines $map.axes.y $yCount
        }
        $lines.Add('    /end CHARACTERISTIC')

    }
    $lines.Add('  /end MODULE')
    $lines.Add('/end PROJECT')

    $outputFullPath = [System.IO.Path]::GetFullPath($OutputPath)
    $directory = [System.IO.Path]::GetDirectoryName($outputFullPath)
    if (-not [System.IO.Directory]::Exists($directory)) {
        $null = [System.IO.Directory]::CreateDirectory($directory)
    }
    $a2lText = ($lines -join [Environment]::NewLine) + [Environment]::NewLine
    [System.IO.File]::WriteAllText($outputFullPath, $a2lText,
        [System.Text.UTF8Encoding]::new($true))
    'Generated A2L 1.7.1: {0}; maps={1}; address base=0x{2:X}.' -f `
        $outputFullPath, @($manifest.maps).Count, $AddressBase
}
catch {
    [Console]::Error.WriteLine("A2L generation failed: {0}" -f $_.Exception.Message)
    exit 1
}
