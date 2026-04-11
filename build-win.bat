@echo off
setlocal EnableExtensions

set "ROOT=%~dp0"
cd /d "%ROOT%"

set "OUTPUT_DIR=%ROOT%executables"
set "PACKAGE_NAME=PortfolioDesk"
set "STAGING_DIR=%OUTPUT_DIR%\%PACKAGE_NAME%"
set "TARGET_ZIP=%OUTPUT_DIR%\%PACKAGE_NAME%.zip"
set "VENV_DIR=%ROOT%.venv-win"
set "VENV_PYTHON=%VENV_DIR%\Scripts\python.exe"
set "RELEASE_DIR=%ROOT%src-tauri\target\release"
set "APP_EXE=%RELEASE_DIR%\portfolio-desk.exe"
set "BACKEND_EXE=%RELEASE_DIR%\portfolio-backend.exe"
set "DATA_DIR=%RELEASE_DIR%\_up_\sample-data"

call :resolve_tool "python.exe" PYTHON_CMD
if errorlevel 1 goto :fail

call :resolve_tool "npm.cmd" NPM_CMD
if errorlevel 1 goto :fail

call :resolve_tool "cargo.exe" CARGO_CMD
if errorlevel 1 goto :fail

call :resolve_tool "powershell.exe" POWERSHELL_CMD
if errorlevel 1 goto :fail

echo Using tools:
echo   python    = %PYTHON_CMD%
echo   npm       = %NPM_CMD%
echo   cargo     = %CARGO_CMD%
echo   powershell= %POWERSHELL_CMD%

if not exist "%VENV_PYTHON%" (
  echo Creating Windows virtualenv...
  "%PYTHON_CMD%" -m venv "%VENV_DIR%"
  if errorlevel 1 goto :fail
)

echo Upgrading pip...
"%VENV_PYTHON%" -m pip install --upgrade pip
if errorlevel 1 goto :fail

echo Installing backend dependencies...
"%VENV_PYTHON%" -m pip install -e ".\backend-python[dev]"
if errorlevel 1 goto :fail

echo Installing frontend dependencies...
call "%NPM_CMD%" install
if errorlevel 1 goto :fail

echo Building Python sidecar...
"%VENV_PYTHON%" scripts\build_sidecar.py
if errorlevel 1 goto :fail

echo Building Tauri release bundle...
call "%NPM_CMD%" run tauri:build
if errorlevel 1 goto :fail

if not exist "%APP_EXE%" (
  echo Missing app executable: %APP_EXE%
  goto :fail
)

if not exist "%BACKEND_EXE%" (
  echo Missing backend executable: %BACKEND_EXE%
  goto :fail
)

if not exist "%DATA_DIR%\prices.csv" (
  echo Missing bundled data file: %DATA_DIR%\prices.csv
  goto :fail
)

if not exist "%DATA_DIR%\transactions.csv" (
  echo Missing bundled data file: %DATA_DIR%\transactions.csv
  goto :fail
)

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"
if exist "%TARGET_ZIP%" del /q "%TARGET_ZIP%"
if exist "%STAGING_DIR%" rmdir /s /q "%STAGING_DIR%"

mkdir "%STAGING_DIR%"
if errorlevel 1 goto :fail

mkdir "%STAGING_DIR%\_up_"
if errorlevel 1 goto :fail

mkdir "%STAGING_DIR%\_up_\sample-data"
if errorlevel 1 goto :fail

copy /y "%APP_EXE%" "%STAGING_DIR%\" >nul
if errorlevel 1 goto :fail

copy /y "%BACKEND_EXE%" "%STAGING_DIR%\" >nul
if errorlevel 1 goto :fail

copy /y "%DATA_DIR%\prices.csv" "%STAGING_DIR%\_up_\sample-data\" >nul
if errorlevel 1 goto :fail

copy /y "%DATA_DIR%\transactions.csv" "%STAGING_DIR%\_up_\sample-data\" >nul
if errorlevel 1 goto :fail

echo Compressing portable package...
"%POWERSHELL_CMD%" -NoProfile -Command "Compress-Archive -Path '%STAGING_DIR%\*' -DestinationPath '%TARGET_ZIP%' -CompressionLevel Optimal"
if errorlevel 1 goto :fail

if not exist "%TARGET_ZIP%" (
  echo Portable archive was not created: %TARGET_ZIP%
  goto :fail
)

echo Done.
echo Portable directory: %STAGING_DIR%
echo Portable archive: %TARGET_ZIP%
echo Extract the zip and run portfolio-desk.exe from the extracted folder.
exit /b 0

:resolve_tool
set "%~2="
for /f "delims=" %%I in ('where %~1 2^>nul') do (
  set "%~2=%%I"
  goto :eof
)
echo Required tool not found on PATH: %~1
echo Open a shell where this dependency is installed and available, then rerun the script.
exit /b 1

:fail
echo Build failed.
exit /b 1
