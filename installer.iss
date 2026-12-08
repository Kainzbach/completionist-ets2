; SPDX-License-Identifier: GPL-3.0-or-later
; Completionist für ETS2 – Installationsprogramm (Inno Setup 6)
; Installiert nur für den aktuellen Benutzer, ohne Administratorrechte.
; Gebaut von GitHub Actions:  iscc /DVersion=x.y.z installer.iss

#ifndef Version
  #define Version "0.0.0"
#endif

[Setup]
AppId={{6B0F3C1E-4D7A-4C55-9A3E-0C0A11E7E752}
AppName=Completionist für ETS2
AppVersion={#Version}
AppVerName=Completionist für ETS2 {#Version}
AppPublisher=Kainzbach
AppPublisherURL=https://github.com/Kainzbach/completionist-ets2
AppSupportURL=https://github.com/Kainzbach/completionist-ets2/issues
DefaultDirName={localappdata}\Programs\Completionist
DefaultGroupName=Completionist
DisableProgramGroupPage=yes
DisableDirPage=auto
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Completionist-Setup-{#Version}
SetupIconFile=completionist.ico
UninstallDisplayIcon={app}\Completionist.exe
UninstallDisplayName=Completionist für ETS2
LicenseFile=LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
AppMutex=CompletionistETS2
CloseApplications=force
RestartApplications=no
; Update ueber eine vorhandene Installation: Sprache, Aufgaben und Ordner von damals uebernehmen,
; Sprachauswahl nur zeigen, wenn die Windows-Sprache weder Deutsch noch Englisch ist
ShowLanguageDialog=auto
UsePreviousLanguage=yes
UsePreviousTasks=yes

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
german.Desktop=Verknüpfung auf dem Desktop anlegen
english.Desktop=Create a desktop shortcut
german.Starten=Completionist jetzt starten
english.Starten=Start Completionist now
german.DatenFrage=Sollen auch deine Completionist-Daten gelöscht werden (Einstellungen, Kartenübersicht, Sicherungen, Protokolle)?%n%nDeine Spielstände bleiben in jedem Fall unverändert.
english.DatenFrage=Also delete your Completionist data (settings, map summary, backups, logs)?%n%nYour saves stay unchanged either way.

[Tasks]
Name: "desktop"; Description: "{cm:Desktop}"; Flags: unchecked

[Files]
Source: "dist\Completionist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[InstallDelete]
; Reste einer älteren Version entfernen, damit keine alten Bibliotheken liegen bleiben
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{userprograms}\Completionist"; Filename: "{app}\Completionist.exe"
Name: "{userdesktop}\Completionist"; Filename: "{app}\Completionist.exe"; Tasks: desktop

[Run]
; Erstinstallation: Haken "jetzt starten" auf der letzten Seite
Filename: "{app}\Completionist.exe"; Parameters: "--nach-update"; Description: "{cm:Starten}"; Flags: nowait postinstall; Check: StartenErlaubt and not IstUpdate
; Update: ohne Rueckfrage direkt wieder starten
Filename: "{app}\Completionist.exe"; Parameters: "--nach-update"; Flags: nowait; Check: StartenErlaubt and IstUpdate

[UninstallDelete]
Type: files; Name: "{userstartup}\Completionist.lnk"

[Code]
var
  Update: Boolean;

function InitializeSetup: Boolean;
begin
  { Gibt es schon eine Installation? (pro Benutzer, daher HKCU) }
  Update := RegValueExists(HKCU,
    'Software\Microsoft\Windows\CurrentVersion\Uninstall\{6B0F3C1E-4D7A-4C55-9A3E-0C0A11E7E752}_is1',
    'UninstallString');
  Result := True;
end;

function IstUpdate: Boolean;
begin
  Result := Update;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  { Beim Update nur der Fortschritt: keine Lizenz, keine Aufgaben, keine Zusammenfassung, keine Abschlussseite }
  Result := Update and ((PageID = wpLicense) or (PageID = wpSelectTasks) or (PageID = wpReady)
                        or (PageID = wpFinished));
end;

function StartenErlaubt: Boolean;
begin
  { /NOSTART=1 (nur fuer automatische Tests): Programm nach der Installation nicht starten }
  Result := ExpandConstant('{param:NOSTART|0}') <> '1';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if (CurUninstallStep = usPostUninstall) and (not UninstallSilent) then
    if MsgBox(CustomMessage('DatenFrage'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(ExpandConstant('{localappdata}\Completionist'), True, True, True);
end;
