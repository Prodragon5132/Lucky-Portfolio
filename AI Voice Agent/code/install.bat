@echo off
setlocal

:: --- Create Virtual Environment ---
echo Creating virtual environment...
python -m venv venv
IF %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to create virtual environment. Make sure Python is installed and in your PATH.
    goto :eof
)
echo Virtual environment created.

:: --- Activate Virtual Environment ---
echo Activating virtual environment...
call venv\Scripts\activate.bat
IF %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to activate virtual environment.
    goto :eof
)
echo Virtual environment activated.

:: --- Install Python Dependencies ---
echo Installing Python dependencies from requirements.txt...
pip install -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to install Python dependencies.
    goto :eof
)
echo Python dependencies installed.

:: --- Clone and Build Whisper.cpp ---
echo Cloning and building Whisper.cpp...
IF NOT EXIST "stt_engine\whisper.cpp" (
    git clone https://github.com/ggerganov/whisper.cpp stt_engine\whisper.cpp
    IF %ERRORLEVEL% NEQ 0 (
        echo Error: Failed to clone whisper.cpp.
        goto :eof
    )
) ELSE (
    echo whisper.cpp already cloned. Skipping clone.
)

:: Change to whisper.cpp directory and build
cd stt_engine\whisper.cpp
:: Try to find a make program
WHERE make >nul 2>&1
IF NOT ERRORLEVEL 1 (
    echo Found 'make' in PATH, using it to build whisper.cpp
    make -j4
) ELSE (
    WHERE mingw32-make >nul 2>&1
    IF NOT ERRORLEVEL 1 (
        echo Found 'mingw32-make' in PATH, using it to build whisper.cpp
        mingw32-make -j4
    ) ELSE (
        :: Check for Visual Studio
        WHERE vswhere >nul 2>&1
        IF NOT ERRORLEVEL 1 (
            FOR /F "usebackq" %%I IN (`vswhere -latest -products * -requires Microsoft.Component.MSBuild -find **\VC\Tools\MSVC\**\Bin\Hostx64\x64\cl.exe`) DO SET VSINSTALLDIR=%%~dpI
            IF NOT DEFINED VSINSTALLDIR (
                FOR /F "usebackq" %%I IN (`vswhere -latest -products * -requires Microsoft.Component.MSBuild -find **\VC\Tools\MSVC\**\Bin\Hostx86\x86\cl.exe`) DO SET VSINSTALLDIR=%%~dpI
            )
            IF DEFINED VSINSTALLDIR (
                echo Found Visual Studio via vswhere, attempting to build whisper.cpp with MSVC nmake...
                call "%VSINSTALLDIR%..\..\VC\Auxiliary\Build\vcvarsall.bat" x64
                nmake
            ) ELSE (
                echo ERROR: No suitable make program found. Please install one of the following and ensure it is in your PATH:
                echo   - make (from MinGW-w64 or MSYS2)
                echo   - mingw32-make (from MinGW-w64)
                echo   - nmake (from Visual Studio Build Tools)
                echo.
                echo After installing, re-run this script.
                goto :eof
            )
        ) ELSE (
            echo ERROR: No suitable make program found and vswhere not found. Please install one of the following and ensure it is in your PATH:
            echo   - make (from MinGW-w64 or MSYS2)
            echo   - mingw32-make (from MinGW-w64)
            echo   - nmake (from Visual Studio Build Tools)
            echo.
            echo After installing, re-run this script.
            goto :eof
        )
    )
)

IF %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to build whisper.cpp.
    cd ..\..\
    goto :eof
)
cd ..\..\
echo Whisper.cpp built successfully.

:: --- Download Whisper Model ---
echo Downloading Whisper model (small.en-us-q4_0.bin)...
IF NOT EXIST "stt_engine\whisper.cpp\ggml-model-whisper-small.en-us-q4_0.bin" (
    powershell -Command "Invoke-WebRequest -Uri 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-model-whisper-small.en-us-q4_0.bin' -OutFile 'stt_engine\whisper.cpp\ggml-model-whisper-small.en-us-q4_0.bin'"
    IF %ERRORLEVEL% NEQ 0 (
        echo Error: Failed to download Whisper model.
        goto :eof
    )
) ELSE (
    echo Whisper model already downloaded. Skipping download.
)
echo Whisper model downloaded.

echo Installation complete!
echo You can now run your AI Voice Agent.
endlocal