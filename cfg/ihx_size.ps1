param(
    [Parameter(Mandatory = $true)][string]$ImagePath,
    [Parameter(Mandatory = $true)][int]$Capacity,
    [Parameter(Mandatory = $false)][int]$MaxUsed = 65536
)

$ErrorActionPreference = 'Stop'
$resolvedPath = (Resolve-Path -LiteralPath $ImagePath).Path
$usedAddresses = [System.Collections.Generic.HashSet[int]]::new()
$baseAddress = [long]0
$eofSeen = $false
$overflowBytes = 0

foreach ($line in [System.IO.File]::ReadLines($resolvedPath)) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    if ($line[0] -ne ':' -or (($line.Length - 1) % 2) -ne 0) {
        throw "Invalid Intel HEX record: $line"
    }

    $bytes = [System.Collections.Generic.List[byte]]::new()
    for ($i = 1; $i -lt $line.Length; $i += 2) {
        $bytes.Add([Convert]::ToByte($line.Substring($i, 2), 16))
    }
    if ($bytes.Count -lt 5 -or $bytes[0] -ne ($bytes.Count - 5)) {
        throw "Invalid Intel HEX record length: $line"
    }

    $checksum = 0
    foreach ($byte in $bytes) { $checksum = ($checksum + $byte) -band 0xFF }
    if ($checksum -ne 0) { throw "Intel HEX checksum mismatch: $line" }

    $recordAddress = ([int]$bytes[1] -shl 8) -bor [int]$bytes[2]
    $recordType = [int]$bytes[3]
    switch ($recordType) {
        0 {
            for ($i = 0; $i -lt [int]$bytes[0]; $i++) {
                $address = $baseAddress + $recordAddress + $i
                if ($address -ge 0 -and $address -lt $Capacity) {
                    [void]$usedAddresses.Add([int]$address)
                } else {
                    $overflowBytes++
                }
            }
        }
        1 { $eofSeen = $true }
        2 { $baseAddress = (([int]$bytes[4] -shl 8) -bor [int]$bytes[5]) -shl 4 }
        4 { $baseAddress = (([int]$bytes[4] -shl 8) -bor [int]$bytes[5]) -shl 16 }
        default { throw "Unsupported Intel HEX record type $recordType" }
    }
}

if (-not $eofSeen) { throw 'Intel HEX EOF record is missing.' }
if ($overflowBytes -gt 0) { throw "Image exceeds $Capacity-byte ROM budget by $overflowBytes byte(s)." }

$used = $usedAddresses.Count
$percent = if ($Capacity -gt 0) { 100.0 * $used / $Capacity } else { 0.0 }
$fileBytes = (Get-Item -LiteralPath $resolvedPath).Length
Write-Output ("ROM occupancy: {0} / {1} bytes ({2:N2}%)." -f $used, $Capacity, $percent)
Write-Output ("ROM budget: {0} / {1} bytes." -f $used, $MaxUsed)
Write-Output ("Intel HEX file size: {0} bytes." -f $fileBytes)
if ($used -gt $MaxUsed) {
    throw "Image exceeds the configured ROM budget of $MaxUsed bytes."
}
