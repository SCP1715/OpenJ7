# OpenJ7 read-only Январь 7.2 K-line probe
# Copyright (C) 2026 Constantin Veltmann
#
# Sends only communication/session setup and read-only diagnostic requests.
# It does not switch to RAM mode, write RAM/flash, clear DTCs, or actuate outputs.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^COM[1-9][0-9]*$')]
    [string]$PortName
)

$ErrorActionPreference = 'Stop'

function ConvertTo-Hex([byte[]]$Bytes) {
    return (($Bytes | ForEach-Object { $_.ToString('X2') }) -join ' ')
}

function Send-Frame([string]$Name, [byte[]]$Frame) {
    $script:Port.DiscardInBuffer()
    $script:Port.DiscardOutBuffer()
    $script:Port.Write($Frame, 0, $Frame.Length)

    $received = [System.Collections.Generic.List[byte]]::new()
    $timer = [System.Diagnostics.Stopwatch]::StartNew()
    $lastByteAt = 0L
    while ($timer.ElapsedMilliseconds -lt 3000) {
        try {
            $received.Add([byte]$script:Port.ReadByte())
            $lastByteAt = $timer.ElapsedMilliseconds
        }
        catch [System.TimeoutException] {
            if ($received.Count -gt 0 -and
                ($timer.ElapsedMilliseconds - $lastByteAt) -ge 150) {
                break
            }
        }
    }

    $reply = $received.ToArray()
    Write-Host ("{0} TX: {1}" -f $Name, (ConvertTo-Hex $Frame))
    if ($reply.Length -eq 0) {
        Write-Host ("{0} RX: <timeout>" -f $Name)
    }
    else {
        Write-Host ("{0} RX: {1}" -f $Name, (ConvertTo-Hex $reply))
    }
    return ,$reply
}

$script:Port = [System.IO.Ports.SerialPort]::new(
    $PortName,
    10400,
    [System.IO.Ports.Parity]::None,
    8,
    [System.IO.Ports.StopBits]::One
)
$script:Port.ReadTimeout = 50
$script:Port.WriteTimeout = 1000
$communicationStarted = $false
$sessionStarted = $false

try {
    $script:Port.Open()
    Write-Host "Открыт $PortName, 10400 бод, 8N1. Только чтение."

    $reply = Send-Frame 'StartCommunication' ([byte[]](0x81,0x10,0xF1,0x81,0x03))
    if ($reply.Length -eq 0) { throw 'Нет ответа на StartCommunication.' }
    $communicationStarted = $true

    $reply = Send-Frame 'StartDiagnosticSession' ([byte[]](0x83,0x10,0xF1,0x10,0x81,0x0A,0x1F))
    if ($reply.Length -eq 0) { throw 'Нет ответа на диагностическую сессию.' }
    $sessionStarted = $true

    # Positive service expected: 0x58; payload: count + count × (DTC16, status8).
    [void](Send-Frame 'ReadDTC' ([byte[]](0x84,0x10,0xF1,0x18,0x00,0xFF,0x00,0x9C)))

    # Euro-2 live-data request; positive service expected: 0x61, subfunction 0x01.
    [void](Send-Frame 'ReadLiveData-1' ([byte[]](0x82,0x10,0xF1,0x21,0x01,0xA5)))
    # The incomplete read-only prefix has no complete service or checksum.
    # A complete read afterwards checks RX timeout recovery without output actuation.
    $partial = [byte[]](0x82,0x10,0xF1,0x21)
    $script:Port.DiscardInBuffer()
    $script:Port.Write($partial, 0, $partial.Length)
    Write-Host ("RX-timeout stimulus TX: {0}; ожидание 1000 мс" -f (ConvertTo-Hex $partial))
    Start-Sleep -Milliseconds 1000
    [void](Send-Frame 'ReadLiveData-2-after-timeout' ([byte[]](0x82,0x10,0xF1,0x21,0x01,0xA5)))
}
finally {
    if ($script:Port.IsOpen) {
        if ($sessionStarted) {
            [void](Send-Frame 'StopDiagnosticSession' ([byte[]](0x81,0x10,0xF1,0x20,0xA2)))
        }
        if ($communicationStarted) {
            [void](Send-Frame 'StopCommunication' ([byte[]](0x81,0x10,0xF1,0x82,0x04)))
        }
        $script:Port.Close()
    }
    $script:Port.Dispose()
}
