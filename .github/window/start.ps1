# Starts Daodan.exe as a person's desktop would, with only Windows and Git on the PATH, and waits for what drives its window.
param([string]$node, [string]$app, [string]$out)
$env:WSL_UTF8 = '1'
Start-Process powershell.exe -WindowStyle Hidden -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "$PSScriptRoot\watch.ps1", $out
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\WindowsPowerShell\v1.0;$env:ProgramFiles\Git\cmd"
# The runner is an administrator, and WebView2 takes the port only from the policy there, not from the variable.
$key = 'HKLM:\Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments'
New-Item $key -Force | Out-Null
New-ItemProperty $key -Name 'Daodan.exe' -Value '--remote-debugging-port=9222' -PropertyType String | Out-Null
Start-Process $app
& $node "$PSScriptRoot\drive.mjs" 'https://github.com/paperless-ngx/paperless-ngx' $out '290' 2>&1 | Tee-Object "$out\drive.log"
exit $LASTEXITCODE
