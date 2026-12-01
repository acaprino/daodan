@echo off
setlocal
set "DOCS_DIR=%~dp0"
set "SITE=%DOCS_DIR%pipeline"

if not exist "%SITE%\index.html" (
    echo Errore: "%SITE%\index.html" non trovato.
    pause
    exit /b 1
)

set "PY="
set "PY_ARGS="
if exist "%DOCS_DIR%..\.venv\Scripts\python.exe" (
    set "PY=%DOCS_DIR%..\.venv\Scripts\python.exe"
) else (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PY=python"
    ) else (
        where py >nul 2>&1
        if not errorlevel 1 (
            set "PY=py"
            set "PY_ARGS=-3"
        )
    )
)

if not defined PY (
    echo Errore: Python non trovato ^(serve .venv oppure python nel PATH^).
    pause
    exit /b 1
)

"%PY%" %PY_ARGS% -I -c "import functools, http.server, signal, sys, threading, webbrowser; signal.signal(signal.SIGINT, lambda *_: sys.exit(0)); B = http.server.SimpleHTTPRequestHandler; M = {**B.extensions_map, '.js': 'application/javascript', '.mjs': 'application/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.html': 'text/html; charset=utf-8'}; H = type('H', (B,), {'extensions_map': M, 'end_headers': lambda self: (self.send_header('Cache-Control', 'no-store'), B.end_headers(self))}); s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=sys.argv[1])); u = f'http://127.0.0.1:{s.server_port}/'; print('Daodan Pipeline:', u, flush=True); print('Chiudi questa finestra o premi Ctrl+C per terminare.', flush=True); (threading.Timer(0.2, webbrowser.open, args=(u,)).start() if '--no-open' not in sys.argv[2:] else None); s.serve_forever()" "%SITE%" %*
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" pause
exit /b %EXIT_CODE%
