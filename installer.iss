; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.1.0"
#endif

[Setup]
AppId={{087560EE-61EF-5ED9-8DE5-AE2657E57EE3}
AppName=LED Sub Chase
AppVersion={#AppVersion}
AppVerName=LED Sub Chase {#AppVersion}
DefaultDirName={autopf}\LED Sub Chase
DefaultGroupName=LED Sub Chase
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDSubChaseSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDSubChase.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDSubChase\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Sub Chase"; Filename: "{app}\LEDSubChase.exe"
Name: "{autodesktop}\LED Sub Chase"; Filename: "{app}\LEDSubChase.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDSubChase.exe"; Description: "&Play LED Sub Chase now"; Flags: nowait postinstall skipifsilent
