param(
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$')][string]$Project = 'pc-poc',
    [ValidateRange(1024,65535)][int]$Port = 4327,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$consoleUrl = "http://127.0.0.1:$Port"
$healthParameters = @{ Uri = "$consoleUrl/api/health"; TimeoutSec = 2 }
if ($PSVersionTable.PSVersion.Major -ge 7) { $healthParameters.NoProxy = $true }
$existing = $null
try { $existing = Invoke-RestMethod @healthParameters } catch { }
if ($null -ne $existing) {
    if ($existing.project_id -ne $Project -or $existing.version -ne '0.2.0') { throw 'Port is serving another project or older application. Stop its known process or choose a different port.' }
    Write-Output "Console already running: $consoleUrl"
    return
}
$pythonCommand = Get-Command -Name $PythonExe -ErrorAction Stop
$entryScript = Join-Path -Path $PSScriptRoot -ChildPath 'scripts\escr.py'
$processArguments = @(('"{0}"' -f $entryScript), '--project', $Project, 'serve', '--port', $Port)
$consoleProcess = Start-Process -FilePath $pythonCommand.Source -ArgumentList $processArguments -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    Start-Sleep -Milliseconds 100
    if ($consoleProcess.HasExited) { throw 'Console process exited; run scripts/escr.py doctor and then serve in a terminal.' }
    try {
        $health = Invoke-RestMethod @healthParameters
        if ($health.project_id -eq $Project) {
            Write-Output "Console running: $consoleUrl (PID $($consoleProcess.Id))"
            return
        }
    } catch { }
}
throw 'Console did not become ready. Check the selected port and Python 3.11+.'
