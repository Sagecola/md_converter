@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Build md_converter.exe

set "SCRIPT_DIR=%~dp0"
set "DIST_DIR=%SCRIPT_DIR%dist"

set "PANDOC_EXE="
set "TYPST_EXE="

call :resolve_tool "pandoc.exe" PANDOC_EXE
if not defined PANDOC_EXE goto :missing_pandoc

call :resolve_tool "typst.exe" TYPST_EXE
if not defined TYPST_EXE goto :missing_typst

where pyinstaller >nul 2>nul
if errorlevel 1 (
    echo [ERROR] PyInstaller is not installed.
    echo Run: pip install pyinstaller
    goto :end_error
)

echo ========================================
echo   Building md_converter.exe
echo ========================================
echo.
echo Pandoc: %PANDOC_EXE%
echo Typst : %TYPST_EXE%
echo.

pyinstaller ^
  --clean ^
  --noconfirm ^
  --onefile ^
  --name "md_converter" ^
  --add-binary "%PANDOC_EXE%;." ^
  --add-binary "%TYPST_EXE%;." ^
  --add-data "%SCRIPT_DIR%template.docx;." ^
  --add-data "%SCRIPT_DIR%template.typ;." ^
  --add-data "%SCRIPT_DIR%template.html.css;." ^
  --add-data "%SCRIPT_DIR%template.html.header;." ^
  "%SCRIPT_DIR%md_converter.py"

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed.
    goto :end_error
)

if exist "%SCRIPT_DIR%input.md" (
    copy /Y "%SCRIPT_DIR%input.md" "%DIST_DIR%\input.md" >nul
)

if exist "%SCRIPT_DIR%使用说明.txt" (
    copy /Y "%SCRIPT_DIR%使用说明.txt" "%DIST_DIR%\使用说明.txt" >nul
)

echo.
echo Build completed: "%DIST_DIR%\md_converter.exe"
echo You can send the whole dist folder to another computer.
goto :end

:resolve_tool
set "%~2="

if exist "%SCRIPT_DIR%%~1" (
    set "%~2=%SCRIPT_DIR%%~1"
    goto :eof
)

if exist "%SCRIPT_DIR%tools\%~1" (
    set "%~2=%SCRIPT_DIR%tools\%~1"
    goto :eof
)

for /f "delims=" %%I in ('where "%~1" 2^>nul') do (
    set "%~2=%%I"
    goto :eof
)
goto :eof

:missing_pandoc
echo [ERROR] pandoc.exe was not found.
echo Put pandoc.exe in one of these places:
echo   1. project root
echo   2. tools subfolder
echo   3. system PATH
goto :end_error

:missing_typst
echo [ERROR] typst.exe was not found.
echo Put typst.exe in one of these places:
echo   1. project root
echo   2. tools subfolder
echo   3. system PATH
goto :end_error

:end_error
echo.
pause
exit /b 1

:end
echo.
pause
exit /b 0
