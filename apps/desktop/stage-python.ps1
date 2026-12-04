# A whole CPython (python-build-standalone) in out/Daodan/runtime, with the wheel of this checkout in it. On a runner of GitHub
# Actions (Verify), after build-program.ps1.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '../..')
python -m pip install -q uv==0.11.28
if ($LASTEXITCODE) { exit 1 }
uv build --wheel --out-dir "$env:RUNNER_TEMP/wheel"
if ($LASTEXITCODE) { exit 1 }
uv python install 3.13 --install-dir "$env:RUNNER_TEMP/python" --no-bin --no-registry
if ($LASTEXITCODE) { exit 1 }
# uv also makes a link named by the minor version alone: the folder is the one that is not a link.
$python = @(Get-ChildItem "$env:RUNNER_TEMP/python" -Directory -Filter 'cpython-3.13.*' | Where-Object { -not $_.LinkType })
if ($python.Count -ne 1) { throw "one Python, not $($python.Count)" }
$runtime = Join-Path $PSScriptRoot 'out/Daodan/runtime'
Move-Item $python[0].FullName $runtime
uv pip install --python "$runtime/python.exe" --break-system-packages (Get-Item "$env:RUNNER_TEMP/wheel/*.whl").FullName
if ($LASTEXITCODE) { exit 1 }
$page = { param($root) (Get-FileHash "$root/daodan/assets/app/index.html").Hash }
$installed = & $page "$runtime/Lib/site-packages"
if ($installed -ne (& $page .)) { throw 'the installed page is not the one of the checkout' }
$bare = (Get-ChildItem $runtime -Recurse -File | Measure-Object Length -Sum).Sum / 1MB
$line = { $ms = & "$runtime/python.exe" -I -B -c "import subprocess, sys, time; before = time.monotonic(); p = subprocess.Popen([sys.executable, '-I', '-B', '-m', 'daodan', 'app', '--desktop', '--work', sys.argv[1]], stdin=subprocess.PIPE, stdout=subprocess.PIPE); p.stdout.readline(); print(round((time.monotonic() - before) * 1000)); p.stdin.close(); sys.exit(p.wait(30))" "$env:RUNNER_TEMP/first"; if ($LASTEXITCODE) { throw 'the server did not start' }; $ms }
$first = & $line
$second = & $line
# The bytecode, made here: a folder a person unzips has it at the first start. By the hash of the source and not by its time, which
# a zip rounds; unchecked, since nobody changes a file of the private Python.
& "$runtime/python.exe" -I -m compileall -q -j 0 --invalidation-mode unchecked-hash -x '[\\/](test|tests|idlelib|turtledemo)[\\/]' "$runtime/Lib"
if ($LASTEXITCODE) { exit 1 }
$ready = & $line
$size = (Get-ChildItem $runtime -Recurse -File | Measure-Object Length -Sum).Sum / 1MB
$summary = @"
- app/index.html: $($installed.ToLower())
- the private Python: $(& "$runtime/python.exe" -I -V), $([Math]::Round($size)) MB, $([Math]::Round($bare)) with no bytecode
- from the start of the server's process to its first line: $first ms the first time and $second ms the second with no bytecode, $ready ms with it
"@
$summary >> $env:GITHUB_STEP_SUMMARY
Write-Host $summary
