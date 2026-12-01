@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "SKILL=%~dp0"
if "%PROJECT%"=="" set "PROJECT=%USERPROFILE%\Documents\resume-project"

call :find_python
if errorlevel 1 (
  echo.
  echo Python 3.10+ with dependencies was not found.
  echo.
  echo Install Python, then run:
  echo   python -m pip install -r "%~dp0requirements.txt"
  echo Or run:
  echo   powershell -ExecutionPolicy Bypass -File "%~dp0install.ps1"
  echo.
  pause
  exit /b 1
)

if /i "%~1"=="--check" (
  echo PYTHON=%PY%
  exit /b 0
)

:menu
cls
echo ============================================================
echo  Resume Skill - Quick Menu
echo ============================================================
echo  Python : %PY%
echo  Project: %PROJECT%
echo.
echo  1. Create project from demo
echo  2. Doctor (check Python / Edge / Word / templates)
echo  3. Mentor draft      (classic-2p, two pages)
echo  4. Compact one-page  (compact-1p)
echo  5. Formal final      (auditor, needs confirmation)
echo  6. Beautify only     (classic-2p, no content audit)
echo  7. Open output folder
echo  8. List layouts
echo  9. Change project path
echo  0. Exit
echo.
set /p CHOICE=Select [0-9]: 

if "%CHOICE%"=="1" goto init
if "%CHOICE%"=="2" goto doctor
if "%CHOICE%"=="3" goto mentor
if "%CHOICE%"=="4" goto compact
if "%CHOICE%"=="5" goto final
if "%CHOICE%"=="6" goto beautify
if "%CHOICE%"=="7" goto openout
if "%CHOICE%"=="8" goto layouts
if "%CHOICE%"=="9" goto changepath
if "%CHOICE%"=="0" goto end
goto menu

:init
if exist "%PROJECT%\resume-content.json" (
  echo.
  echo Project already exists: %PROJECT%
  set /p OVERWRITE=Overwrite demo files? [y/N]: 
  if /i not "%OVERWRITE%"=="y" goto menu
  "%PY%" "%SKILL%resume.py" init --dest "%PROJECT%" --force
) else (
  "%PY%" "%SKILL%resume.py" init --dest "%PROJECT%"
)
echo.
pause
goto menu

:doctor
echo.
"%PY%" "%SKILL%resume.py" doctor
echo.
pause
goto menu

:mentor
call :check_project || goto menu
echo.
"%PY%" "%SKILL%resume.py" build --project "%PROJECT%" --mode mentor --layout classic-2p
echo.
pause
goto menu

:compact
call :check_project || goto menu
echo.
"%PY%" "%SKILL%resume.py" build --project "%PROJECT%" --mode mentor --layout compact-1p
echo.
pause
goto menu

:final
call :check_project || goto menu
echo.
echo Formal final will run the auditor review.
echo Type YES to confirm the content is accurate.
set /p CONFIRM=Confirm? [YES/N]: 
if /i not "%CONFIRM%"=="YES" (
  echo Cancelled.
  pause
  goto menu
)
"%PY%" "%SKILL%resume.py" build --project "%PROJECT%" --mode auditor --layout classic-2p --confirm
echo.
pause
goto menu

:beautify
call :check_project || goto menu
echo.
"%PY%" "%SKILL%resume.py" build --project "%PROJECT%" --mode beautify --layout classic-2p
echo.
pause
goto menu

:openout
if exist "%PROJECT%\_out" (
  start "" "%PROJECT%\_out"
) else (
  echo No output folder yet. Generate a draft first.
  pause
)
goto menu

:layouts
echo.
"%PY%" "%SKILL%resume.py" layouts
echo.
pause
goto menu

:changepath
echo.
set /p PROJECT=New project path: 
if "%PROJECT%"=="" set "PROJECT=%USERPROFILE%\Documents\resume-project"
echo Project set to: %PROJECT%
pause
goto menu

:check_project
if not exist "%PROJECT%\resume-content.json" (
  echo.
  echo Project not found: %PROJECT%
  echo Use menu 1 to create it from the demo first.
  pause
  exit /b 1
)
exit /b 0

:find_python
set "PY="
python -c "import docx, fitz, playwright" >nul 2>nul
if not errorlevel 1 (
  set "PY=python"
  exit /b 0
)
for %%P in (
  "%USERPROFILE%\anaconda3\python.exe"
  "%USERPROFILE%\miniconda3\python.exe"
  "C:\ProgramData\Anaconda3\python.exe"
  "C:\ProgramData\miniconda3\python.exe"
) do (
  if exist "%%~P" (
    "%%~P" -c "import docx, fitz, playwright" >nul 2>nul
    if not errorlevel 1 (
      set "PY=%%~P"
      exit /b 0
    )
  )
)
exit /b 1

:end
endlocal
exit /b 0
