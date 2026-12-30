#define MyAppName "DeskBoxels"
#define MyAppVersion "2.0"
#define MyAppPublisher "Kevinzin-tuga"
#define MyAppExeName "DeskBoxels.exe"

[Setup]
AppId={{8C7E2B4A-5F19-4C3B-9D2E-7A1B4F6E8C21}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer_out
OutputBaseFilename=DeskBoxels-Setup-v2.0
SetupIconFile=assets\icon.ico
WizardSmallImageFile=assets\wizard_small.bmp
WizardImageFile=assets\wizard_large.bmp
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
CloseApplications=yes
RestartApplications=yes
UninstallDisplayIcon={app}\icon.ico

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "startupentry"; Description: "Start DeskBoxels automatically when signing in to Windows"; GroupDescription: "Startup:"; Flags: checkedonce

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\wizard_small.bmp"; DestDir: "{app}\assets"; Flags: ignoreversion; Flags: skipifsourcedoesntexist
Source: "assets\wizard_large.bmp"; DestDir: "{app}\assets"; Flags: ignoreversion; Flags: skipifsourcedoesntexist

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#MyAppName}"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: startupentry

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
