@echo off
:: setup_task.bat
:: Creates a Windows Task Scheduler job that runs the AV News Digest
:: every day at 08:00 AM Pacific Standard Time.
::
:: Run this script as Administrator once, then forget about it.
:: The task will survive reboots.

setlocal

set TASK_NAME=AV_News_Digest
set SCRIPT_DIR=%~dp0
set PYTHON_EXE=python
set SCRIPT="%SCRIPT_DIR%main.py"

:: Detect python path (use full path for reliability in scheduled tasks)
for /f "delims=" %%i in ('where python') do (
    set PYTHON_EXE=%%i
    goto :found_python
)
:found_python

echo.
echo === AV News Digest — Task Scheduler Setup ===
echo.
echo Script directory : %SCRIPT_DIR%
echo Python           : %PYTHON_EXE%
echo Task name        : %TASK_NAME%
echo Schedule         : Daily at 08:00 (machine local time)
echo.
echo NOTE: Set your machine timezone to Pacific Time for exact 8 AM PST delivery.
echo       Or adjust the /ST value below to match your local offset.
echo.

:: Delete existing task if present
schtasks /delete /tn "%TASK_NAME%" /f >nul 2>&1

:: Create the scheduled task
:: /ST 08:00  = start time
:: /SC DAILY  = run daily
:: /F         = force (overwrite if exists)
schtasks /create ^
  /tn "%TASK_NAME%" ^
  /tr "\"%PYTHON_EXE%\" %SCRIPT%" ^
  /sc DAILY ^
  /st 08:00 ^
  /sd %DATE% ^
  /rl HIGHEST ^
  /f

if %errorlevel% equ 0 (
    echo.
    echo [OK] Task "%TASK_NAME%" created successfully.
    echo      It will run every day at 08:00 using:
    echo      %PYTHON_EXE% %SCRIPT%
    echo.
    echo To verify: schtasks /query /tn "%TASK_NAME%"
    echo To run now: schtasks /run /tn "%TASK_NAME%"
    echo To remove:  schtasks /delete /tn "%TASK_NAME%" /f
) else (
    echo.
    echo [ERROR] Failed to create task. Try running this script as Administrator.
)

pause
