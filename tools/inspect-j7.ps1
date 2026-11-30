param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Path,

    [switch]$ShowRecordHeaders,

    [switch]$ShowDisplayDescriptorCandidates,

    [switch]$ShowHeaderString
)

$ErrorActionPreference = 'Stop'
$resolvedPath = (Resolve-Path -LiteralPath $Path).Path
$bytes = [System.IO.File]::ReadAllBytes($resolvedPath)

if ($bytes.Length -lt 4 -or
    [System.Text.Encoding]::ASCII.GetString($bytes, 0, 3) -ne 'CTM') {
    throw "Not a recognized CTM/J7 file: $resolvedPath"
}

$encoding = [System.Text.Encoding]::GetEncoding(1251)
"File: $resolvedPath"
"Size: $($bytes.Length) bytes; signature: CTM; version byte: $($bytes[3])"

if ($ShowHeaderString -and $bytes.Length -gt 0x17) {
    $headerLength = [int]$bytes[0x16]
    if ($headerLength -gt 0 -and $headerLength -le 63 -and
        0x17 + $headerLength -le $bytes.Length) {
        $headerText = $encoding.GetString($bytes, 0x17, $headerLength)
        if ($headerText -notmatch '[\x00-\x08\x0B\x0C\x0E-\x1F]') {
            'Candidate length-prefixed header text @0x000016 len={0}: {1}' -f `
                $headerLength, $headerText
        }
    }
}

"Tagged CP1251 strings (tag 0x03, big-endian 32-bit length):"

$found = 0
for ($offset = 0; $offset -le $bytes.Length - 5; $offset++) {
    if ($bytes[$offset] -ne 0x03 -or
        $bytes[$offset + 1] -ne 0 -or
        $bytes[$offset + 2] -ne 0 -or
        $bytes[$offset + 3] -ne 0) {
        continue
    }

    $length = [int]$bytes[$offset + 4]
    if ($length -lt 2 -or $length -gt 512 -or
        $offset + 5 + $length -gt $bytes.Length) {
        continue
    }

    $value = $encoding.GetString($bytes, $offset + 5, $length)
    if ($value.IndexOf([char]0) -ge 0 -or
        $value -match '[\x00-\x08\x0B\x0C\x0E-\x1F]') {
        continue
    }

    '0x{0:X6} len={1,3}  {2}' -f $offset, $length, $value
    $found++
}

if ($found -eq 0) {
    'No records matching this preliminary string pattern were found.'
}
else {
    "Matched $found candidate string records. This is a diagnostic scan, not a full parser."
}

if ($ShowRecordHeaders) {
    'Candidate tag-03 records with a 64-byte data block followed by tag 0x04:'
    $records = 0
    for ($offset = 0; $offset -le $bytes.Length - 5; $offset++) {
        if ($bytes[$offset] -ne 0x03 -or
            $bytes[$offset + 1] -ne 0 -or
            $bytes[$offset + 2] -ne 0 -or
            $bytes[$offset + 3] -ne 0) {
            continue
        }

        $length = [int]$bytes[$offset + 4]
        $tagOffset = $offset + 5 + 64
        if ($length -lt 2 -or $length -gt 64 -or
            $tagOffset + 12 -gt $bytes.Length -or
            $bytes[$tagOffset] -ne 0x04) {
            continue
        }

        $value = $encoding.GetString($bytes, $offset + 5, $length)
        if ($value.IndexOf([char]0) -ge 0 -or
            $value -notmatch '[\p{IsCyrillic}]') {
            continue
        }

        $rawHeader = ($bytes[$tagOffset..($tagOffset + 11)] |
            ForEach-Object { $_.ToString('X2') }) -join ' '
        '0x{0:X6}  {1}  | after-64-byte-block @0x{2:X6}: {3}' -f `
            $offset, $value, $tagOffset, $rawHeader
        $records++
    }

    "Matched $records candidate records. Header bytes are shown raw; their semantics are unknown."
}

$latin1 = [System.Text.Encoding]::GetEncoding(28591)
$asciiView = $latin1.GetString($bytes)
$handles = [System.Text.RegularExpressions.Regex]::Matches(
    $asciiView,
    '!\d{3}-[0-9A-F]{4}-[0-9A-F]{2}(?:[0-9A-F]{2})?'
)
if ($handles.Count -gt 0) {
    'Candidate map identifiers:'
    foreach ($match in $handles) {
        '0x{0:X6}  {1}' -f $match.Index, $match.Value
    }

    $cp1251 = [System.Text.Encoding]::GetEncoding(1251)
    $labeled = 0
    'Candidate label/identifier pairs (length-prefix and zero-padding heuristic):'
    foreach ($match in $handles) {
        $idStart = $match.Index
        if ($idStart -lt 1 -or $bytes[$idStart - 1] -ne $match.Length) {
            continue
        }

        $minOffset = [Math]::Max(0, $idStart - 128)
        $candidate = $null
        $candidateLength = 0
        for ($prefixOffset = $minOffset; $prefixOffset -lt $idStart - 1; $prefixOffset++) {
            $labelLength = [int]$bytes[$prefixOffset]
            if ($labelLength -lt 3 -or $labelLength -gt 80 -or
                $prefixOffset + 1 + $labelLength -gt $idStart - 1) {
                continue
            }

            $paddingIsZero = $true
            for ($paddingOffset = $prefixOffset + 1 + $labelLength;
                $paddingOffset -lt $idStart - 1; $paddingOffset++) {
                if ($bytes[$paddingOffset] -ne 0) {
                    $paddingIsZero = $false
                    break
                }
            }
            if (-not $paddingIsZero) {
                continue
            }

            $label = $cp1251.GetString($bytes, $prefixOffset + 1, $labelLength)
            if ($label -notmatch '\p{IsCyrillic}' -or
                $label -match '[\x00-\x08\x0B\x0C\x0E-\x1F]') {
                continue
            }

            if ($labelLength -gt $candidateLength) {
                $candidate = $label
                $candidateLength = $labelLength
            }
        }

        if ($null -ne $candidate) {
            '0x{0:X6}  {1}  | {2}' -f $idStart, $match.Value,
                $candidate.Replace([string][char]10, ' ')
            $labeled++
        }
    }
    "Matched $labeled candidate label/identifier pairs. Pairing is heuristic."
}

if ($ShowDisplayDescriptorCandidates) {
    'Candidate fixed-width display descriptors (not a complete record parse):'
    $descriptors = 0
    for ($offset = 0; $offset -le $bytes.Length - 66; $offset++) {
        $labelLength = [int]$bytes[$offset]
        if ($labelLength -lt 3 -or $labelLength -gt 63 -or
            $bytes[$offset + 65] -ne 0x04) {
            continue
        }

        $paddingIsZero = $true
        for ($paddingOffset = $offset + 1 + $labelLength;
            $paddingOffset -lt $offset + 65; $paddingOffset++) {
            if ($bytes[$paddingOffset] -ne 0) {
                $paddingIsZero = $false
                break
            }
        }
        if (-not $paddingIsZero) { continue }

        $label = $encoding.GetString($bytes, $offset + 1, $labelLength)
        if ($label -notmatch '[\p{IsCyrillic}]' -or
            $label -match '[\x00-\x08\x0B\x0C\x0E-\x1F]') {
            continue
        }

        $tagOffset = $offset + 65
        $headerLength = [Math]::Min(12, $bytes.Length - $tagOffset)
        $rawHeader = ($bytes[$tagOffset..($tagOffset + $headerLength - 1)] |
            ForEach-Object { $_.ToString('X2') }) -join ' '
        '0x{0:X6}  {1}  | tag-04 candidate @0x{2:X6}: {3}' -f `
            $offset, $label, $tagOffset, $rawHeader
        $descriptors++
    }
    "Matched $descriptors candidate display descriptors. Labels and tag bytes are not a decoded map/address link."
}
