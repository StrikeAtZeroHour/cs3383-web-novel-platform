@echo off
REM ============================================================================
REM  start-server.cmd -- launch the InkWell Django dev server
REM
REM  Usage (from anywhere):
REM      start-server.cmd            -> 127.0.0.1:8000
REM      start-server.cmd 8080       -> 127.0.0.1:8080
REM      start-server.cmd --no-deps  -> skip the dependency check
REM
REM  What it does:
REM    1. finds the repo root and the project venv (.venv)
REM    2. installs/updates dependencies from src\requirements.txt
REM       (skipped automatically when the venv already satisfies them)
REM    3. runs migrations (safe to repeat)
REM    4. starts `manage.py runserver`
REM
REM  Press Ctrl+C in this window to stop the server.
REM ============================================================================

setlocal EnableDelayedExpansion

REM ---- 1. arguments ----------------------------------------------------------
set "PORT="
set "CHECK_DEPS=1"

:parse_args
if "%~1"=="" goto args_done
if /i "%~1"=="--no-deps" ( set "CHECK_DEPS=0" & shift & goto parse_args )
if /i "%~1"=="--force-deps" ( set "CHECK_DEPS=1" & shift & goto parse_args )
if "%PORT%"=="" ( set "PORT=%~1" & shift & goto parse_args )
echo [server] ignoring unknown argument: %~1
shift
goto parse_args
:args_done
if "%PORT%"=="" set "PORT=8000"

REM ---- 2. repo root = folder containing this script --------------------------
set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

set "REQ=%ROOT%\src\requirements.txt"
set "STAMP=%ROOT%\.venv\.requirements.stamp"
set "HASH_TMP=%TEMP%\inkwell_req_hash.txt"

echo [server] repo : %ROOT%

REM ---- 3. pick a Python ------------------------------------------------------
set "PY=%ROOT%\.venv\Scripts\python.exe"
set "USED_VENV=1"
if not exist "%PY%" (
    echo [server] no .venv found, falling back to Python on PATH
    set "PY=python"
    set "USED_VENV=0"
)

"%PY%" --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [server] ERROR: no usable Python found.
    echo          Expected: %ROOT%\.venv\Scripts\python.exe
    echo          Create it with:  py -m venv .venv
    echo.
    pause
    exit /b 1
)

if not exist "%ROOT%\src\manage.py" (
    echo [server] ERROR: src\manage.py not found under %ROOT%
    pause
    exit /b 1
)

REM ---- 4. dependencies -------------------------------------------------------
if "%CHECK_DEPS%"=="1" call :install_deps
if errorlevel 1 (
    echo.
    echo [server] ERROR: dependency installation failed. See the output above.
    echo.
    pause
    exit /b 1
)

REM ---- 5. migrations ---------------------------------------------------------
cd /d "%ROOT%\src"

echo [server] running migrations...
"%PY%" manage.py migrate --noinput
if errorlevel 1 (
    echo [server] ERROR: migrate failed, aborting.
    pause
    exit /b 1
)

REM ---- 6. start --------------------------------------------------------------
echo.
echo ============================================================
echo   InkWell dev server
echo     app   http://127.0.0.1:%PORT%/
echo     admin http://127.0.0.1:%PORT%/admin/
echo   Stop with Ctrl+C
echo ============================================================
echo.

"%PY%" manage.py runserver 127.0.0.1:%PORT%

REM keep the window open if the server crashed instead of being Ctrl+C'd
if errorlevel 1 (
    echo.
    echo [server] runserver exited with an error.
    pause
)

endlocal
exit /b 0


REM ============================================================================
REM  :install_deps -- install requirements.txt only when it changed.
REM
REM  The repo path contains spaces ("project 2026"), and `for /f` runs its
REM  command through `cmd /c`, which splits quoted paths. To stay safe the
REM  hash is written to a temp file and read back with `set /p` instead of
REM  capturing stdout.
REM ============================================================================
:install_deps
if not exist "%REQ%" (
    echo [server] WARNING: %REQ% not found, skipping dependency check.
    exit /b 0
)

if "%USED_VENV%"=="0" (
    echo [server] WARNING: running outside .venv; dependency check skipped.
    exit /b 0
)

set "REQ_PATH=%REQ%"
set "HASH_OUT=%HASH_TMP%"
"%PY%" -c "import hashlib,os;open(os.environ['HASH_OUT'],'w').write(hashlib.sha256(open(os.environ['REQ_PATH'],'rb').read()).hexdigest())" >nul 2>&1

set "REQ_HASH="
if exist "%HASH_TMP%" (
    for /f "usebackq delims=" %%H in ("%HASH_TMP%") do if not defined REQ_HASH set "REQ_HASH=%%H"
    del "%HASH_TMP%" >nul 2>&1
)

if not defined REQ_HASH (
    echo [server] WARNING: could not hash requirements.txt, installing anyway.
)

REM --- fast path: requirements unchanged AND imports still work --------------
if not defined REQ_HASH goto install_deps_run
if not exist "%STAMP%" goto install_deps_run

set "OLD_HASH="
for /f "usebackq delims=" %%H in ("%STAMP%") do if not defined OLD_HASH set "OLD_HASH=%%H"

if not "!OLD_HASH!"=="!REQ_HASH!" goto install_deps_run

"%PY%" -c "import django, deep_translator" >nul 2>&1
if errorlevel 1 (
    echo [server] requirements.txt unchanged but a package is missing, repairing...
    goto install_deps_run
)

echo [server] dependencies unchanged ^(requirements.txt not modified^)
exit /b 0

:install_deps_run

REM --- slow path: install anything missing ------------------------------------
echo [server] checking / installing dependencies from requirements.txt...
"%PY%" -m pip install -r "%REQ%" --disable-pip-version-check
if errorlevel 1 exit /b 1

"%PY%" -c "import django" >nul 2>&1
if errorlevel 1 (
    echo [server] ERROR: Django still missing after install.
    exit /b 1
)

"%PY%" -c "import deep_translator" >nul 2>&1
if errorlevel 1 (
    echo [server] WARNING: deep_translator missing; the Translate button will
    echo          answer "Translation service is unavailable."
    echo          Install manually: .venv\Scripts\pip install deep-translator
) else (
    echo [server] dependencies OK
)

if defined REQ_HASH >"%STAMP%" echo !REQ_HASH!
exit /b 0