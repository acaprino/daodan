@echo off
setlocal
set "ROOT=%~dp0"
set "TAURI_DIR=%ROOT%apps\desktop\src-tauri"
set "DEBUG_DIR=%TAURI_DIR%\target\debug"
set "EXE=%DEBUG_DIR%\daodan-desktop.exe"
set "LOG=%APPDATA%\dev.daodan.desktop\server.log"

set "SKIP_BUILD=0"
if /I "%~1"=="--no-build" set "SKIP_BUILD=1"

if not exist "%ROOT%.venv\Scripts\python.exe" (
    echo [0/3] Creazione ambiente virtuale ^(.venv^)...
    pushd "%ROOT%"
    uv venv "%ROOT%.venv" && uv pip install --python "%ROOT%.venv\Scripts\python.exe" -e "%ROOT%"
    if errorlevel 1 (
        popd
        echo Errore durante la creazione di .venv.
        pause
        exit /b 1
    )
    popd
) else (
    "%ROOT%.venv\Scripts\python.exe" -I -m daodan app --help >nul 2>&1
    if errorlevel 1 (
        echo [0/3] Aggiornamento dipendenze Python in .venv...
        pushd "%ROOT%"
        uv pip install --python "%ROOT%.venv\Scripts\python.exe" -e "%ROOT%"
        if errorlevel 1 (
            popd
            echo Errore durante l'aggiornamento di .venv.
            pause
            exit /b 1
        )
        popd
    )
)

if "%SKIP_BUILD%"=="0" (
    if not exist "%ROOT%viewer\node_modules\@acaprino\sigrid\package.json" (
        echo [0/3] Installazione dipendenze viewer ^(npm ci^)...
        pushd "%ROOT%viewer"
        call npm ci
        if errorlevel 1 (
            popd
            echo Errore durante npm ci in viewer.
            pause
            exit /b 1
        )
        popd
    )

    echo [1/3] Build pagine viewer e start...
    pushd "%ROOT%viewer"
    call npm run build
    if errorlevel 1 (
        popd
        echo Errore durante la build di viewer.
        pause
        exit /b 1
    )
    popd

    echo [2/3] Compilazione Daodan Desktop ^(debug^)...
    pushd "%TAURI_DIR%"
    cargo build --locked --features custom-protocol
    if errorlevel 1 (
        popd
        echo Errore durante cargo build. Chiudi eventuali finestre di Daodan gia' aperte e riprova.
        pause
        exit /b 1
    )
    popd
) else (
    if not exist "%EXE%" (
        echo Errore: "%EXE%" non trovato. Avvia senza --no-build la prima volta.
        pause
        exit /b 1
    )
)

echo [3/3] Collegamento runtime Python al .venv locale...
if not exist "%DEBUG_DIR%\runtime" (
    mklink /J "%DEBUG_DIR%\runtime" "%ROOT%.venv\Scripts" >nul
    if errorlevel 1 (
        echo Errore: impossibile creare il collegamento "%DEBUG_DIR%\runtime".
        pause
        exit /b 1
    )
)
if not exist "%DEBUG_DIR%\Lib" (
    mklink /J "%DEBUG_DIR%\Lib" "%ROOT%.venv\Lib" >nul
    if errorlevel 1 (
        echo Errore: impossibile creare il collegamento "%DEBUG_DIR%\Lib".
        pause
        exit /b 1
    )
)
copy /Y "%ROOT%.venv\pyvenv.cfg" "%DEBUG_DIR%\pyvenv.cfg" >nul

set "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9333"
set "DAODAN_EXE=%EXE%"

echo.
echo Avvio Daodan Desktop ^(debug, checkout locale^)...
echo - Sorgenti Python: %ROOT%daodan
echo - DevTools: F12 nella finestra oppure http://127.0.0.1:9333
echo - Log server: %LOG%
echo Chiudi la finestra di Daodan per terminare.
echo.

powershell -NoProfile -Command "$p = Start-Process -FilePath $env:DAODAN_EXE -PassThru; $log = Join-Path $env:APPDATA 'dev.daodan.desktop\server.log'; for ($i = 0; $i -lt 50 -and -not (Test-Path $log) -and -not $p.HasExited; $i++) { Start-Sleep -Milliseconds 100 }; if (Test-Path $log) { $fs = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite, Delete'); $sr = [IO.StreamReader]::new($fs); try { while (-not $p.HasExited) { while ($null -ne ($line = $sr.ReadLine())) { Write-Host $line }; Start-Sleep -Milliseconds 200 }; while ($null -ne ($line = $sr.ReadLine())) { Write-Host $line } } finally { $sr.Dispose() } }"
set "EXIT_CODE=%ERRORLEVEL%"

echo.
echo Daodan Desktop chiuso.
pause
exit /b %EXIT_CODE%
