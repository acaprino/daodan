# The tests of the window's Rust, on a runner of GitHub Actions (Verify). Not by `cargo test`: the job Cargo puts the tests in
# lets no process leave it, and a test needs one that does. The build also leaves the fake server of the smoke
# (target/debug/examples/fake_server.exe).
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'src-tauri')
$built = cargo test --locked --no-run --message-format=json | ForEach-Object { $_ | ConvertFrom-Json }
if ($LASTEXITCODE) { $built | Where-Object reason -EQ compiler-message | ForEach-Object { $_.message.rendered }; exit 1 }
$tests = @($built | Where-Object { $_.reason -eq 'compiler-artifact' -and $_.profile.test -and $_.executable -and $_.target.kind -contains 'bin' })
if ($tests.Count -ne 1) { throw "one test program, not $($tests.Count)" }
& $tests[0].executable
exit $LASTEXITCODE
