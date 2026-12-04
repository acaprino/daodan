# The program as it is shipped, in out/Daodan, and the same one with WebView2's debugging port open, out/Probe.exe, which only
# the smoke starts. The arguments of a window replace those wry gives one that has none, so they are here too. On a runner of
# GitHub Actions (Verify).
$ErrorActionPreference = 'Stop'
$out = Join-Path $PSScriptRoot 'out'
Set-Location (Join-Path $PSScriptRoot 'src-tauri')
$built = 'target/release/daodan-desktop.exe'
Remove-Item $built -ErrorAction SilentlyContinue
Remove-Item $out -Recurse -Force -ErrorAction SilentlyContinue
cargo build --locked --release --features custom-protocol
if ($LASTEXITCODE) { exit 1 }
$null = New-Item -ItemType Directory "$out/Daodan"
Copy-Item $built "$out/Daodan/Daodan.exe"
$conf = Get-Content tauri.conf.json -Raw | ConvertFrom-Json
$browser = '--remote-debugging-port=9333 --disable-features=msWebOOUI,msPdfOOUI,msSmartScreenProtection --autoplay-policy=no-user-gesture-required'
$conf.app.windows[0] | Add-Member additionalBrowserArgs $browser
$env:TAURI_CONFIG = @{ app = @{ windows = $conf.app.windows } } | ConvertTo-Json -Depth 9 -Compress
cargo build --locked --release --features custom-protocol
if ($LASTEXITCODE) { exit 1 }
Copy-Item $built "$out/Probe.exe"
