@echo off
echo 📦 Creating Clean Source Code ZIP...
echo.

set "DESKTOP=%USERPROFILE%\Desktop"
set "ZIPNAME=Log_Insight_Tool.zip"
set "ZIPPATH=%DESKTOP%\%ZIPNAME%"
set "TEMPDIR=%TEMP%\LogInsightClean"

echo 🗂️  Preparing clean package...
echo 📁 Destination: %ZIPPATH%

REM Remove existing ZIP and temp directory
if exist "%ZIPPATH%" del "%ZIPPATH%"
if exist "%TEMPDIR%" rmdir /s /q "%TEMPDIR%"

REM Create temp directory
mkdir "%TEMPDIR%"

echo.
echo 📋 Copying essential files...

REM Copy main application files
if exist "app.py" (
    copy "app.py" "%TEMPDIR%\" >nul
    echo    ✅ app.py
)
if exist "parser_utils.py" (
    copy "parser_utils.py" "%TEMPDIR%\" >nul
    echo    ✅ parser_utils.py
)
if exist "ai_assistant.py" (
    copy "ai_assistant.py" "%TEMPDIR%\" >nul
    echo    ✅ ai_assistant.py
)
if exist "image_processor.py" (
    copy "image_processor.py" "%TEMPDIR%\" >nul
    echo    ✅ image_processor.py
)
if exist "chat_interface.py" (
    copy "chat_interface.py" "%TEMPDIR%\" >nul
    echo    ✅ chat_interface.py
)

REM Copy configuration files
if exist "requirements.txt" (
    copy "requirements.txt" "%TEMPDIR%\" >nul
    echo    ✅ requirements.txt
)
if exist "README.md" (
    copy "README.md" "%TEMPDIR%\" >nul
    echo    ✅ README.md
)
if exist "gemini_config.py" (
    copy "gemini_config.py" "%TEMPDIR%\" >nul
    echo    ✅ gemini_config.py
)
if exist "start_app.bat" (
    copy "start_app.bat" "%TEMPDIR%\" >nul
    echo    ✅ start_app.bat
)
if exist "Dockerfile" (
    copy "Dockerfile" "%TEMPDIR%\" >nul
    echo    ✅ Dockerfile
)

REM Copy directories
if exist "sample_logs" (
    xcopy "sample_logs" "%TEMPDIR%\sample_logs\" /E /I /Q >nul
    echo    ✅ sample_logs\
)
if exist "templates" (
    xcopy "templates" "%TEMPDIR%\templates\" /E /I /Q >nul
    echo    ✅ templates\
)

echo.
echo 📦 Creating ZIP archive...

REM Use PowerShell to create ZIP
powershell -Command "Compress-Archive -Path '%TEMPDIR%\*' -DestinationPath '%ZIPPATH%' -Force"

if exist "%ZIPPATH%" (
    echo ✅ ZIP file created successfully!
    echo.
    echo 📊 Package Information:
    echo    📦 File: %ZIPPATH%
    for %%A in ("%ZIPPATH%") do echo    📏 Size: %%~zA bytes
    echo    📋 Contents: Clean source code only
    echo.
    echo 🎉 Ready for upload to company portal!
    echo.
    echo 🗂️  Opening Desktop folder...
    explorer "%DESKTOP%"
) else (
    echo ❌ Error creating ZIP file
)

REM Clean up
rmdir /s /q "%TEMPDIR%"

pause
