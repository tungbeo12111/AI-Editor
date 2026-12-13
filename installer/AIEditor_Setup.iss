; Modified by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0).
; Script Inno Setup cho AI Editor
; Ho tro: Chon thu muc cai dat, tao Desktop icon, tu dong cai Microsoft Visual C++ Redistributable x64 (kiem tra phien ban >= 14.43)

#define MyAppName "AI Editor"
#define MyAppVersion "9.3.0"
#define MyAppPublisher "AI Editor"
#define MyAppURL "https://github.com/tungbeo12111/AI-Editor"
#define MyAppExeName "AIEditor.exe"
#define MyAppMutexName "Local\AIEditor.SingleInstance"

[Setup]
AppId={{C2E79AD4-B421-4321-BF82-063DD4D1270C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}.0
AppMutex={#MyAppMutexName}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DisableDirPage=no
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=no
AllowNoIcons=yes
OutputDir=..\dist_installer
OutputBaseFilename=AIEditor_Setup
SetupIconFile=..\assets\capcap.ico
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
ArchitecturesAllowed=x64compatible
PrivilegesRequired=admin

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Dirs]
Name: "{app}"; Permissions: users-modify

[Files]
; Bo source ung dung tu PyInstaller dist
Source: "..\dist\AIEditor\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Microsoft Visual C++ 2015-2022 Redistributable (x64)
Source: "vc_redist.x64.exe"; DestDir: "{tmp}"; Flags: ignoreversion deleteafterinstall; Check: not IsVCRedistSufficient

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon; IconFilename: "{app}\{#MyAppExeName}"

[Run]
; Tu dong cai ngam Visual C++ Redistributable neu may nguoi dung chua co
Filename: "{tmp}\vc_redist.x64.exe"; Parameters: "/install /quiet /norestart"; Flags: waituntilterminated; Check: not IsVCRedistSufficient; StatusMsg: "Installing Microsoft Visual C++ Redistributable (x64)..."

; Khoi dong ung dung sau khi cai dat xong
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
const
  CapCapRunningError = 'AI Editor is still running. Close AI Editor and its background processes before installing this update.';

function CheckCapCapProcesses: String;
var
  Locator, Service, Processes: Variant;
begin
  Result := '';
  if CheckForMutexes('{#MyAppMutexName}') then
  begin
    Result := CapCapRunningError;
    Exit;
  end;
  try
    Locator := CreateOleObject('WbemScripting.SWbemLocator');
    Service := Locator.ConnectServer('.', 'root\CIMV2');
    Processes := Service.ExecQuery('SELECT ProcessId FROM Win32_Process WHERE Name = ''{#MyAppExeName}''');
    if Processes.Count > 0 then
      Result := CapCapRunningError;
  except
    Result := 'Unable to check whether AI Editor is running. Please retry the installer after closing AI Editor.';
    Log('AI Editor process check failed: ' + GetExceptionMessage);
  end;
end;

function InitializeSetup: Boolean;
var
  ErrorMessage: String;
begin
  ErrorMessage := CheckCapCapProcesses;
  Result := ErrorMessage = '';
  if not Result then
    SuppressibleMsgBox(ErrorMessage, mbError, MB_OK, IDOK);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := CheckCapCapProcesses;
end;

// The bundled NeMo runtime is built with the VS 2022 14.43 toolset.
function IsVCRedistSufficient: Boolean;
var
  Installed: Cardinal;
  Minor: Cardinal;
  RootKey: Integer;
  RegPath: String;
begin
  Result := False;
  RegPath := 'SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\X64';

  // Try 64-bit registry first, then 32-bit view
  if not RegQueryDWordValue(HKLM64, RegPath, 'Installed', Installed) then
    if not RegQueryDWordValue(HKLM, RegPath, 'Installed', Installed) then
      Exit; // Key doesn't exist at all - not installed

  if Installed <> 1 then
    Exit; // Marked as not installed

  if RegQueryDWordValue(HKLM64, RegPath, 'Minor', Minor) or
     RegQueryDWordValue(HKLM, RegPath, 'Minor', Minor) then
  begin
    if Minor >= 43 then
      Result := True;
  end;
  // If Minor key missing, assume it's old enough to need upgrade
end;
