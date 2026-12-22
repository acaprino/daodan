# What the machine has left, every 10 seconds, and Daodan's WSL machine from inside while it runs.
param([string]$out)
$env:WSL_UTF8 = '1'
for ($n = 0; ; $n++) {
  $o = Get-CimInstance Win32_OperatingSystem
  $v = (Get-Process vmmemWSL -ErrorAction SilentlyContinue).WorkingSet64
  $c = (Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average
  $d = (Get-PSDrive C).Free
  $line = '{0:HH:mm:ss} free {1:N1} GB, commit left {2:N1} GB, WSL {3:N1} GB, CPU {4}%, C: {5:N1} GB' -f (Get-Date), ($o.FreePhysicalMemory/1MB), ($o.FreeVirtualMemory/1MB), ($v/1GB), $c, ($d/1GB)
  if ($n % 3 -eq 0 -and (wsl --list --running --quiet) -contains 'daodan-kiri') {
    $m = wsl -d daodan-kiri --cd / --exec cat /proc/meminfo /proc/loadavg | Where-Object { $_ -match '^(MemTotal|MemFree|MemAvailable|SwapTotal|SwapFree):|^\d+\.\d+ ' }
    $line += ' | ' + (($m -replace '\s+', ' ') -join ', ')
  }
  Add-Content "$out\memoria.txt" $line
  Start-Sleep 10
}
