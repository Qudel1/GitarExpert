@echo off
rem Pravi dist\GitarExpert\GitarExpert.exe, a ako je instaliran Inno Setup i
rem installer\Setup.exe. Pokrece se duplim klikom.
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo Nema virtuelnog okruzenja. Napravite ga komandom: py -3.14 -m venv .venv
    pause
    exit /b 1
)

"%PY%" -c "import PyInstaller, PIL, PyQt6" 2>nul || "%PY%" -m pip install -r requirements-dev.txt || (
    echo Instalacija alata nije uspela. Proverite internet i verziju Pythona.
    pause
    exit /b 1
)

"%PY%" -m PyInstaller --noconfirm --clean GitarExpert.spec || (
    echo Pakovanje nije uspelo. Ako je GitarExpert pokrenut iz foldera dist, zatvorite ga.
    pause
    exit /b 1
)
echo.
echo Napravljeno: %CD%\dist\GitarExpert\GitarExpert.exe

set "ISCC="
for %%D in (
    "%ProgramFiles(x86)%\Inno Setup 6" "%ProgramFiles%\Inno Setup 6"
    "%LOCALAPPDATA%\Programs\Inno Setup 6" "%ProgramFiles(x86)%\Inno Setup 7"
    "%ProgramFiles%\Inno Setup 7" "%LOCALAPPDATA%\Programs\Inno Setup 7"
) do if exist "%%~D\ISCC.exe" set "ISCC=%%~D\ISCC.exe"

if not defined ISCC (
    echo Setup.exe nije napravljen, jer Inno Setup nije instaliran.
    echo Preuzmite ga sa https://jrsoftware.org/isdl.php i ponovo pokrenite build.bat.
    pause
    exit /b 0
)

"%ISCC%" /Qp GitarExpert.iss || (
    echo Setup.exe nije napravljen.
    pause
    exit /b 1
)
echo Napravljeno: %CD%\installer\Setup.exe
pause
