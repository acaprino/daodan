# The records of the run so far, beside the pictures and the state the driver writes.
New-Item -ItemType Directory -Force result | Out-Null
$repositories = "$env:USERPROFILE\.daodan\app\repositories"
Copy-Item "$env:APPDATA\dev.daodan.desktop\server.log" result -ErrorAction SilentlyContinue
Get-ChildItem $repositories -Recurse -Directory -Filter dynamic-runs -ErrorAction SilentlyContinue |
  ForEach-Object { Get-ChildItem $_.FullName -Recurse -File -Include *.log, *.json | Where-Object Length -lt 5MB } |
  ForEach-Object { Copy-Item $_.FullName (Join-Path result ($_.Directory.Name + '-' + $_.Name)) -Force -ErrorAction SilentlyContinue }
Copy-Item "$env:LOCALAPPDATA\Daodan\engines\kiri\*\daemon.log" result -ErrorAction SilentlyContinue
Get-ChildItem $repositories -Recurse -File -Filter 'engine-pass*' -ErrorAction SilentlyContinue |
  Where-Object Length -lt 5MB | ForEach-Object { Copy-Item $_.FullName result -Force -ErrorAction SilentlyContinue }
Get-ChildItem $repositories -Recurse -File -Filter container-runs.jsonl -ErrorAction SilentlyContinue |
  Where-Object Length -lt 5MB | ForEach-Object { Copy-Item $_.FullName "result\runs-$($_.Directory.Parent.Name)-$($_.Directory.Name).jsonl" -Force -ErrorAction SilentlyContinue }
Get-ChildItem result | Where-Object Name -Match '^(intervals|out-observed)' | Remove-Item
Get-PSDrive C, D | Format-Table Name, Used, Free
exit 0
