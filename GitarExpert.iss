; Inno Setup: pravi installer\Setup.exe od foldera dist\GitarExpert.
; Prvo pokrenite build.bat. On poziva i ovaj fajl ako je Inno Setup instaliran.

#define Naziv "GitarExpert"
#define Ikona AddBackslash(SourcePath) + "build\logo.ico"

[Setup]
; AppId se ne menja: po njemu nova verzija prepoznaje staru.
AppId={{6F0C9B52-3B0E-4C59-9C0B-7E5A1D2F8A41}
AppName={#Naziv}
AppVersion=1.0
AppPublisher=Lazar Stojkovic
DefaultDirName={autopf}\{#Naziv}
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=installer
OutputBaseFilename=Setup
UninstallDisplayIcon={app}\{#Naziv}.exe
WizardStyle=modern
#if FileExists(Ikona)
SetupIconFile={#Ikona}
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[InstallDelete]
; Da pri nadogradnji ne ostanu biblioteke iz stare verzije.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\{#Naziv}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#Naziv}"; Filename: "{app}\{#Naziv}.exe"
Name: "{autodesktop}\{#Naziv}"; Filename: "{app}\{#Naziv}.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\{#Naziv}.exe"; Description: "{cm:LaunchProgram,{#Naziv}}"; Flags: nowait postinstall skipifsilent

; Baza sa sacuvanim sesijama je u %LOCALAPPDATA%\GitarExpert i deinstalacija je
; namerno ne brise.
