@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul
title Markdown Converter

set "SCRIPT_DIR=%~dp0"
set "INPUT_FILE=%SCRIPT_DIR%input.md"
set "HAS_FAILURE=0"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found.
    echo Please install Python and try again.
    goto :end
)

echo ========================================
echo   Markdown to Document Converter
echo ========================================
echo.
echo Input file: %INPUT_FILE%
echo Runner: python md_converter.py

if not exist "%INPUT_FILE%" (
    echo.
    echo [ERROR] Input file not found: "%INPUT_FILE%"
    goto :end
)

:menu
cls
echo ========================================
echo   Markdown to Document Converter
echo ========================================
echo.
echo Input file: "%INPUT_FILE%"
echo Runner: python md_converter.py
echo.
echo Select output format:
echo   1. Word ^(.docx^)
echo   2. PDF
echo   3. HTML
echo   4. All formats ^(.docx + .pdf + .html^)
echo   5. Exit
echo.
choice /c 12345 /n /m "Select [1/2/3/4/5]: "

if errorlevel 5 goto :end
if errorlevel 4 goto :convert_all
if errorlevel 3 (
    set "FORMAT=html"
    goto :convert_one
)
if errorlevel 2 (
    set "FORMAT=pdf"
    goto :convert_one
)
set "FORMAT=docx"
goto :convert_one

:convert_one
echo.
echo Converting to %FORMAT% ...
call :run_converter "%INPUT_FILE%" "%FORMAT%"
if errorlevel 1 (
    echo.
    echo Conversion failed. Check the error output above.
    goto :end
)
echo.
echo Conversion completed.
echo Output file should be in the same directory as the input file.
goto :end

:convert_all
set "HAS_FAILURE=0"
echo.
echo Converting Word, PDF, and HTML in sequence...
call :convert_step 1 3 docx
call :convert_step 2 3 pdf
call :convert_step 3 3 html
echo.
if "%HAS_FAILURE%"=="0" (
    echo All conversions completed.
    echo Output files should be in the same directory as the input file.
) else (
    echo Some conversions failed. Check the error output above.
)
goto :end

:convert_step
echo.
echo [%~1/%~2] Converting to %~3 ...
call :run_converter "%INPUT_FILE%" "%~3"
if errorlevel 1 (
    set "HAS_FAILURE=1"
    echo [%~3] Failed.
) else (
    echo [%~3] Completed.
)
goto :eof

:run_converter
python "%SCRIPT_DIR%md_converter.py" "%~1" "%~2"
exit /b %errorlevel%

:end
echo.
pause
