param(
    [Parameter(Mandatory = $true)]
    [string]$InspectorPath
)

$ErrorActionPreference = 'Stop'

$testDirectory = Join-Path ([System.IO.Path]::GetTempPath()) (
    'openj7-inspect-j7-' + [System.Guid]::NewGuid().ToString('N')
)
$fixturePath = Join-Path $testDirectory 'variable-id.j7'
$headerFixturePath = Join-Path $testDirectory 'header-string.b79'

try {
    [System.IO.Directory]::CreateDirectory($testDirectory) | Out-Null
    [byte[]]$fixture = New-Object byte[] 128
    [byte[]]$signature = [byte[]]@(0x43, 0x54, 0x4D, 0x01)
    [System.Array]::Copy($signature, 0, $fixture, 0, $signature.Length)

    [byte[]]$shortId = [System.Text.Encoding]::ASCII.GetBytes('!001-613C-40')
    $fixture[16] = [byte]$shortId.Length
    [System.Array]::Copy($shortId, 0, $fixture, 17, $shortId.Length)

    [byte[]]$longId = [System.Text.Encoding]::ASCII.GetBytes('!003-5EF2-5EF4')
    $fixture[40] = [byte]$longId.Length
    [System.Array]::Copy($longId, 0, $fixture, 41, $longId.Length)
    [System.IO.File]::WriteAllBytes($fixturePath, $fixture)

    $output = & $InspectorPath -Path $fixturePath
    $outputText = $output -join [Environment]::NewLine
    if ($outputText -notmatch '!001-613C-40' -or
        $outputText -notmatch '!003-5EF2-5EF4' -or
        $outputText -match '!003-5EF2-5E(?:\s|$)') {
        throw "Inspector did not preserve both variable-length IDs:`n$outputText"
    }

    [byte[]]$headerFixture = New-Object byte[] 128
    [byte[]]$headerSignature = [byte[]]@(0x43, 0x54, 0x4D, 0x03)
    [System.Array]::Copy($headerSignature, 0, $headerFixture, 0,
        $headerSignature.Length)
    $headerText = [System.Text.Encoding]::ASCII.GetBytes('Test')
    $headerFixture[0x16] = [byte]$headerText.Length
    [System.Array]::Copy($headerText, 0, $headerFixture, 0x17,
        $headerText.Length)
    [System.IO.File]::WriteAllBytes($headerFixturePath, $headerFixture)

    $headerOutput = & $InspectorPath -Path $headerFixturePath -ShowHeaderString
    $headerOutputText = $headerOutput -join [Environment]::NewLine
    if (($headerOutputText -notmatch 'header-string\.b79') -or
        ($headerOutputText -notmatch 'len=4: Test')) {
        throw "Inspector did not report the candidate header string:`n$headerOutputText"
    }

    'J7 inspector variable-length ID test passed.'
    'CTM header-string candidate test passed.'
}
finally {
    if (Test-Path -LiteralPath $testDirectory) {
        Remove-Item -LiteralPath $testDirectory -Recurse -Force
    }
}
