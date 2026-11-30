param(
    [Parameter(Mandatory = $true)]
    [string]$ManifestPath,

    [Parameter(Mandatory = $true)]
    [string]$BinPath
)

$ErrorActionPreference = 'Stop'

function Read-UnsignedInteger([object]$Value, [string]$Name) {
    if ($Value -is [string] -and $Value -match '^0[xX][0-9A-Fa-f]+$') {
        return [Convert]::ToInt64($Value.Substring(2), 16)
    }

    if ($Value -is [bool] -or $Value -isnot [ValueType]) {
        throw "$Name must be a non-negative integer or a 0x-prefixed hex string."
    }

    $number = [decimal]$Value
    if ($number -lt 0 -or $number -ne [decimal]::Truncate($number)) {
        throw "$Name must be a non-negative integer."
    }
    return [int64]$number
}

function Assert-FiniteNumber([object]$Value, [string]$Name) {
    if ($Value -is [bool] -or $Value -isnot [ValueType]) {
        throw "$Name must be a finite number."
    }

    $number = [double]$Value
    if ([double]::IsNaN($number) -or [double]::IsInfinity($number)) {
        throw "$Name must be a finite number."
    }
    return $number
}

function Assert-Axis($Axis, [int]$ExpectedCount, [string]$Name) {
    if ([string]::IsNullOrWhiteSpace([string]$Axis.label) -or
        [string]::IsNullOrWhiteSpace([string]$Axis.unit)) {
        throw "$Name axis requires non-empty label and unit fields."
    }

    $points = @($Axis.values)
    if ($points.Count -ne $ExpectedCount) {
        throw "$Name axis has $($points.Count) points; expected $ExpectedCount."
    }

    $previous = [double]::NegativeInfinity
    for ($index = 0; $index -lt $points.Count; $index++) {
        $point = Assert-FiniteNumber $points[$index] "$Name.values[$index]"
        if ($point -le $previous) {
            throw "$Name axis values must be strictly increasing."
        }
        $previous = $point
    }
}

try {
    $manifestFullPath = (Resolve-Path -LiteralPath $ManifestPath).Path
    $binFullPath = (Resolve-Path -LiteralPath $BinPath).Path
    $utf8 = [System.Text.UTF8Encoding]::new($false, $true)
    $manifestText = $utf8.GetString([System.IO.File]::ReadAllBytes($manifestFullPath))
    $manifest = ConvertFrom-Json -InputObject $manifestText
    $binInfo = Get-Item -LiteralPath $binFullPath
    $binLength = [int64]$binInfo.Length

    if ([int]$manifest.schema_version -ne 1) {
        throw 'schema_version must be 1.'
    }
    if ([string]::IsNullOrWhiteSpace([string]$manifest.target)) {
        throw 'target must be a non-empty string.'
    }

    if ($null -ne $manifest.binary.expected_size) {
        $expectedSize = Read-UnsignedInteger $manifest.binary.expected_size 'binary.expected_size'
        if ($expectedSize -ne $binLength) {
            throw "BIN size is $binLength bytes; manifest expects $expectedSize."
        }
    }
    if (-not [string]::IsNullOrWhiteSpace([string]$manifest.binary.sha256)) {
        $expectedHash = ([string]$manifest.binary.sha256).ToUpperInvariant()
        if ($expectedHash -notmatch '^[0-9A-F]{64}$') {
            throw 'binary.sha256 must contain exactly 64 hexadecimal characters.'
        }
        $actualHash = (Get-FileHash -LiteralPath $binFullPath -Algorithm SHA256).Hash
        if ($actualHash -ne $expectedHash) {
            throw "BIN SHA-256 mismatch: expected $expectedHash, got $actualHash."
        }
    }

    $maps = @($manifest.maps)
    if ($maps.Count -eq 0) {
        throw 'maps must contain at least one map declaration.'
    }

    $supportedStorage = @{
        u8 = 1; i8 = 1
        u16le = 2; u16be = 2; i16le = 2; i16be = 2
    }
    $seenIds = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase)
    $ranges = [System.Collections.Generic.List[object]]::new()

    foreach ($map in $maps) {
        $id = [string]$map.id
        if ([string]::IsNullOrWhiteSpace($id) -or -not $seenIds.Add($id)) {
            throw "Map id is missing or duplicated: '$id'."
        }
        if ([string]::IsNullOrWhiteSpace([string]$map.label)) {
            throw "Map '$id' requires a non-empty label."
        }
        if ([string]::IsNullOrWhiteSpace([string]$map.tree_path)) {
            throw "Map '$id' requires a non-empty tree_path."
        }

        $storage = ([string]$map.storage).ToLowerInvariant()
        if (-not $supportedStorage.ContainsKey($storage)) {
            throw "Map '$id' uses unsupported storage '$storage'."
        }
        $cellBytes = [int64]$supportedStorage[$storage]
        $columns = Read-UnsignedInteger $map.dimensions.x "Map '$id' dimensions.x"
        $rows = Read-UnsignedInteger $map.dimensions.y "Map '$id' dimensions.y"
        if ($columns -lt 1 -or $rows -lt 1 -or $columns * $rows -gt 65536) {
            throw "Map '$id' dimensions are empty or exceed 65536 cells."
        }

        Assert-Axis $map.axes.x ([int]$columns) "Map '$id' X"
        Assert-Axis $map.axes.y ([int]$rows) "Map '$id' Y"

        if ([string]::IsNullOrWhiteSpace([string]$map.value.unit)) {
            throw "Map '$id' requires value.unit."
        }
        $scale = Assert-FiniteNumber $map.value.scale "Map '$id' value.scale"
        $null = Assert-FiniteNumber $map.value.offset "Map '$id' value.offset"
        if ($scale -eq 0) {
            throw "Map '$id' value.scale must not be zero."
        }

        $address = Read-UnsignedInteger $map.address "Map '$id' address"
        $rowBytes = $columns * $cellBytes
        $rowStride = if ($null -eq $map.row_stride_bytes) {
            $rowBytes
        }
        else {
            Read-UnsignedInteger $map.row_stride_bytes "Map '$id' row_stride_bytes"
        }
        if ($rowStride -lt $rowBytes) {
            throw "Map '$id' row_stride_bytes is smaller than one row."
        }

        $rangeEndExclusive = $address + (($rows - 1) * $rowStride) + $rowBytes
        if ($rangeEndExclusive -gt $binLength) {
            throw ("Map '{0}' ends at 0x{1:X}; BIN has {2} bytes." -f `
                $id, $rangeEndExclusive, $binLength)
        }

        $ranges.Add([pscustomobject]@{
            Id = $id
            Start = $address
            EndExclusive = $rangeEndExclusive
            OverlayGroup = [string]$map.overlay_group
        })
        'OK {0}: {1}x{2} {3} at 0x{4:X}-0x{5:X}' -f `
            $id, $columns, $rows, $storage, $address, ($rangeEndExclusive - 1)
    }

    for ($left = 0; $left -lt $ranges.Count; $left++) {
        for ($right = $left + 1; $right -lt $ranges.Count; $right++) {
            $a = $ranges[$left]
            $b = $ranges[$right]
            if ($a.Start -lt $b.EndExclusive -and $b.Start -lt $a.EndExclusive) {
                if ([string]::IsNullOrWhiteSpace($a.OverlayGroup) -or
                    $a.OverlayGroup -cne $b.OverlayGroup) {
                    throw "Maps '$($a.Id)' and '$($b.Id)' overlap without the same overlay_group."
                }
                'INFO intentional overlay: {0} / {1} ({2})' -f `
                    $a.Id, $b.Id, $a.OverlayGroup
            }
        }
    }

    'Manifest valid: target={0}; maps={1}; BIN={2} bytes.' -f `
        $manifest.target, $maps.Count, $binLength
    exit 0
}
catch {
    [Console]::Error.WriteLine("Manifest validation failed: {0}" -f $_.Exception.Message)
    exit 1
}
