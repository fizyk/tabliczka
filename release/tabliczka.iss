; The installer of the Windows program, compiled with Inno Setup 6 after
; PyInstaller and release/notices.py have filled dist/:
;
;     ISCC.exe /DAppVersion=<version> release\tabliczka.iss

[Setup]
; Never change AppId: a newer version replaces the installed one by it.
AppId={{F0C51255-519F-45C7-9CBF-8F4D7C424EE3}
AppName=tabliczka
AppVersion={#AppVersion}
; For the current account only, without asking for administrator rights.
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\tabliczka
DisableDirPage=yes
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\tabliczka.exe
OutputDir=..\dist
OutputBaseFilename=tabliczka-setup

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; The libraries of the version installed before, so that none of them stays.
Type: filesandordirs; Name: "{app}\_internal"
; The desktop icon of an earlier install, when it is no longer wanted.
Type: files; Name: "{autodesktop}\tabliczka.lnk"; Tasks: not desktopicon

[Files]
Source: "..\dist\tabliczka\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\dist\LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\tabliczka"; Filename: "{app}\tabliczka.exe"
Name: "{autodesktop}\tabliczka"; Filename: "{app}\tabliczka.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\tabliczka.exe"; Description: "{cm:LaunchProgram,tabliczka}"; Flags: nowait postinstall skipifsilent
