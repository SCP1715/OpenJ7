param(
    [Parameter(Mandatory = $true)]
    [string]$Image,
    [Parameter(Mandatory = $true)]
    [string]$Listing,
    [string]$CheckName = 'OpenJ7_Smoke_Check',
    [switch]$XramResetScenario,
    [int]$StackReserveBytes = 0,
    [int]$MinimumStackBytes = 150,
    [int]$TimeoutMilliseconds = 10000,
    [string]$CpuType = '51',
    [string]$Ucsim = 'C:\Program Files\SDCC\bin\s51.exe'
)

$imagePath = (Resolve-Path -LiteralPath $Image).Path
$listingPath = (Resolve-Path -LiteralPath $Listing).Path
$ucsimPath = (Resolve-Path -LiteralPath $Ucsim).Path
$listingText = [System.IO.File]::ReadAllText($listingPath)
$exitMatch = [regex]::Match(
    $listingText,
    '(?m)^\s*([0-9A-Fa-f]{6})\s+\d+\s+__sdcc_program_exit:'
)

if (-not $exitMatch.Success) {
    throw 'Linker listing does not contain __sdcc_program_exit.'
}

$exitAddress = $exitMatch.Groups[1].Value
$resetMatch = [regex]::Match(
    $listingText,
    '(?m)^\s*([0-9A-Fa-f]{6})\s+\d+\s+__interrupt_vect:'
)
if (-not $resetMatch.Success) {
    throw 'Linker listing does not contain __interrupt_vect.'
}
$resetAddress = [Convert]::ToInt32($resetMatch.Groups[1].Value, 16).ToString('X')
if ($XramResetScenario) {
    $map = [System.IO.File]::ReadAllText([System.IO.Path]::ChangeExtension($imagePath, '.map'))
    if ($map -notmatch '(?m)^C:\s+([0-9A-Fa-f]+)\s+_HAL_Watchdog_Request_Reset\b') {
        throw 'Missing watchdog reset entry'
    }
    $wdt = [Convert]::ToInt32($Matches[1], 16).ToString('X')
    if ($listingText -notmatch '(?m)^\s*([0-9A-Fa-f]{6})\s+\d+\s+_session\s*=') {
        throw 'Missing XRAM session marker'
    }
    $sessionAddress = $Matches[1]
}
$arguments = "-t $CpuType -q -c - `"$Image`""
$processInfo = [System.Diagnostics.ProcessStartInfo]::new()
$processInfo.FileName = $ucsimPath
$processInfo.Arguments = $arguments
$processInfo.WorkingDirectory = (Get-Location).Path
$processInfo.UseShellExecute = $false
$processInfo.RedirectStandardInput = $true
$processInfo.RedirectStandardOutput = $true
$processInfo.RedirectStandardError = $true

$process = [System.Diagnostics.Process]::new()
$process.StartInfo = $processInfo
if (-not $process.Start()) {
    throw 'Could not start uCsim.'
}

$process.StandardInput.WriteLine("pc 0x$resetAddress")
$process.StandardInput.WriteLine("break 0x$exitAddress")
if ($XramResetScenario) {
    $process.StandardInput.WriteLine("set memory xram 0x$sessionAddress 0")
    $process.StandardInput.WriteLine("break 0x$wdt")
    foreach ($attempt in 1..2) {
        $process.StandardInput.WriteLine('run')
        $process.StandardInput.WriteLine("pc 0x$resetAddress")
    }
}
$process.StandardInput.WriteLine('run')
$process.StandardInput.WriteLine('state')
$process.StandardInput.WriteLine('quit')
$process.StandardInput.Close()
if (-not $process.WaitForExit($TimeoutMilliseconds)) {
    $process.Kill()
    $timeoutSeconds = [Math]::Ceiling($TimeoutMilliseconds / 1000.0)
    throw "${CheckName}: FAIL (uCsim exceeded the ${timeoutSeconds}-second timeout)."
}
$stdout = $process.StandardOutput.ReadToEnd()
$stderr = $process.StandardError.ReadToEnd()

Write-Output $stdout
if ($stderr.Length -gt 0) {
    Write-Output $stderr
}

$breakReached = $stdout -match "Stop at 0x0*${exitAddress}: \(104\) Breakpoint"
if ($XramResetScenario) {
    $stops = [regex]::Matches($stdout, '(?i)Stop at 0x([0-9a-f]+): \(104\) Breakpoint')
    if ($stops.Count -ne 3 -or
        [Convert]::ToInt32($stops[0].Groups[1].Value, 16) -ne [Convert]::ToInt32($wdt, 16) -or
        [Convert]::ToInt32($stops[1].Groups[1].Value, 16) -ne [Convert]::ToInt32($wdt, 16)) {
        throw 'Expected two watchdog requests followed by main exit'
    }
    $finalStop = $stdout.Substring($stops[2].Index)
} else {
    $finalStop = $stdout
}
$mainReturnedSuccess = $finalStop -match 'DPTR=\s+0x0*0000\b'
$stackMatch = [regex]::Match(
    $stdout,
    'Most value of stack pointer=\s*0x([0-9A-Fa-f]+)'
)
$stackHeadroom = 0
if ($stackMatch.Success) {
    $maxStackPointer = [Convert]::ToInt32($stackMatch.Groups[1].Value, 16)
    $stackHeadroom = 0xFF - $maxStackPointer - $StackReserveBytes
}
$imageLoaded = $stdout -match "0x0*${resetAddress}\s+02\s+[0-9A-Fa-f]{2}\s+[0-9A-Fa-f]{2}\s+LJMP"

if ($process.ExitCode -ne 0 -or -not $breakReached -or
    -not $mainReturnedSuccess -or -not $imageLoaded -or
    $stdout -match 'Stack overflow|Erroneous instruction') {
    throw "${CheckName}: FAIL (uCsim did not confirm main success)."
}
if (-not $stackMatch.Success) {
    throw "${CheckName}: FAIL (uCsim did not report maximum SP)."
}
if ($stackHeadroom -lt $MinimumStackBytes) {
    throw "${CheckName}: FAIL (stack headroom $stackHeadroom bytes; required $MinimumStackBytes)."
}

Write-Output "${CheckName}: PASS (main returned 0; stopped at 0x${exitAddress}; stack headroom ${stackHeadroom} bytes)."
