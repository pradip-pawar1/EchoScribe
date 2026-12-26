
#define MyAppName "EchoScribe"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Pradip Pawar"
#define MyAppExeName "EchoScribe.exe"

[Setup]
AppId={{A7D2B6E1-8C43-4D91-B5F2-2E7C9A6D3101}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\EchoScribe
DefaultGroupName=EchoScribe
UninstallDisplayIcon={app}\{#MyAppExeName}
SetupIconFile=assets\logo.ico
OutputDir=installer_output
OutputBaseFilename=EchoScribe-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\EchoScribe\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\EchoScribe"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{autodesktop}\EchoScribe"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch EchoScribe"; Flags: postinstall nowait skipifsilent
