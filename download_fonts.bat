@echo off
REM KvEnjoy Font Downloader - Windows Batch Script
REM Usage: download_fonts.bat [options]

setlocal enabledelayedexpansion

REM Default values
set URL=http://www.kvenjoy.com/
set OUTPUT=fonts
set WORKERS=5
set MODE=download

REM Parse command line arguments
:parse_args
if "%~1"=="" goto end_args
if /i "%~1"=="--url" (
    set URL=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--output" (
    set OUTPUT=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--workers" (
    set WORKERS=%~2
    shift
    shift
    goto parse_args
)
if /i "%~1"=="--list-only" (
    set MODE=list
    shift
    goto parse_args
)
if /i "%~1"=="--gui" (
    set MODE=gui
    shift
    goto parse_args
)
if /i "%~1"=="--help" (
    goto show_help
)
shift
goto parse_args

:end_args

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.6 or later
    pause
    exit /b 1
)

REM Install requirements
echo Installing required packages...
python -m pip install -r requirements.txt

REM Create output directory
if not exist "%OUTPUT%" mkdir "%OUTPUT%"

REM Run based on mode
if /i "%MODE%"=="gui" (
    echo Starting GUI version...
    python font_downloader_gui.py --url "%URL%" --output "%OUTPUT%" --workers %WORKERS%
) else if /i "%MODE%"=="list" (
    echo Listing available fonts...
    python font_downloader.py --url "%URL%" --output "%OUTPUT%" --workers %WORKERS% --list-only
) else (
    echo Starting font download...
    python font_downloader.py --url "%URL%" --output "%OUTPUT%" --workers %WORKERS%
)

goto end

:show_help
echo KvEnjoy Font Downloader - Windows Version
echo.
echo Usage: %~nx0 [options]
echo.
echo Options:
echo   --url URL         Website URL (default: http://www.kvenjoy.com/)
echo   --output DIR      Output directory (default: fonts)
echo   --workers NUM     Number of concurrent downloads (default: 5)
echo   --list-only       Only list fonts, don't download
echo   --gui             Start GUI version
echo   --help            Show this help message
echo.
echo Examples:
echo   %~nx0
echo   %~nx0 --output "C:\MyFonts" --workers 10
echo   %~nx0 --list-only
echo   %~nx0 --gui

:end
pause