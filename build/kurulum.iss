; Basit Programlama Dili - Inno Setup Kurulum Betiği
; Derlemek için: ISCC.exe build\kurulum.iss (veya: python build\derle.py --kurulum)

#define UygulamaAdi "Basit"
#define UygulamaSurumu "1.2.3"
#define Yayinci "Basit"
#define ExeAdi "basit.exe"

[Setup]
AppId={{8E9A7B2C-4F1D-4A3E-9C6B-2D5E8F1A3C4B}
AppName={#UygulamaAdi}
AppVersion={#UygulamaSurumu}
AppPublisher={#Yayinci}
DefaultDirName={localappdata}\Programs\Basit
DefaultGroupName={#UygulamaAdi}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=.
OutputBaseFilename=basit-kurulum
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ChangesEnvironment=yes
ChangesAssociations=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"

[Tasks]
Name: "patheklemek"; Description: "Terminalde her yerden kullanmak için PATH'e ekle (önerilen)"; GroupDescription: "Sistem entegrasyonu:"
Name: "uzanti"; Description: ".basit dosyalarını Basit ile ilişkilendir (çift tıklayınca çalışır)"; GroupDescription: "Sistem entegrasyonu:"
Name: "vscode"; Description: "VS Code kuruluysa Basit Dili eklentisini otomatik kur"; GroupDescription: "Editör desteği:"

[Files]
Source: "..\editor\vscode\bin\basit-win.exe"; DestDir: "{app}"; DestName: "{#ExeAdi}"; Flags: ignoreversion
Source: "dist\basit-ide.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\third_party_licenses\Panda3D-LICENSE.txt"; DestDir: "{app}\licenses"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
#if FileExists("basit-dili.vsix")
Source: "basit-dili.vsix"; DestDir: "{app}"; Flags: ignoreversion
#endif

[Icons]
Name: "{group}\Basit (Etkileşimli Mod)"; Filename: "{app}\{#ExeAdi}"
Name: "{group}\Basit IDE"; Filename: "{app}\basit-ide.exe"
Name: "{group}\Basit'i Kaldır"; Filename: "{uninstallexe}"

[Registry]
; .basit dosya uzantısı ilişkilendirmesi (kullanıcı düzeyinde, yönetici izni gerekmez)
Root: HKCU; Subkey: "Software\Classes\.basit"; ValueType: string; ValueName: ""; ValueData: "BasitDosyasi"; Flags: uninsdeletevalue; Tasks: uzanti
Root: HKCU; Subkey: "Software\Classes\BasitDosyasi"; ValueType: string; ValueName: ""; ValueData: "Basit Program Dosyası"; Flags: uninsdeletekey; Tasks: uzanti
Root: HKCU; Subkey: "Software\Classes\BasitDosyasi\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#ExeAdi},0"; Tasks: uzanti
Root: HKCU; Subkey: "Software\Classes\BasitDosyasi\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#ExeAdi}"" ""%1"""; Tasks: uzanti

[Run]
#if FileExists("basit-dili.vsix")
Filename: "cmd.exe"; Parameters: "/c where code >nul 2>&1 && code --install-extension ""{app}\basit-dili.vsix"" --force"; Flags: runhidden waituntilterminated; StatusMsg: "VS Code eklentisi kuruluyor..."; Tasks: vscode
#endif
Filename: "{app}\{#ExeAdi}"; Description: "Basit etkileşimli modunu başlat"; Flags: nowait postinstall skipifsilent unchecked

[Code]
const
  EnvKey = 'Environment';

procedure PathEkle(Klasor: string);
var
  MevcutPath: string;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', MevcutPath) then
    MevcutPath := '';

  if Pos(';' + Uppercase(Klasor) + ';', ';' + Uppercase(MevcutPath) + ';') > 0 then
    Exit;

  if (MevcutPath <> '') and (MevcutPath[Length(MevcutPath)] <> ';') then
    MevcutPath := MevcutPath + ';';

  RegWriteStringValue(HKCU, EnvKey, 'Path', MevcutPath + Klasor);
end;

procedure PathSil(Klasor: string);
var
  MevcutPath, Aranan, YeniPath: string;
  P: Integer;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', MevcutPath) then
    Exit;

  YeniPath := ';' + MevcutPath + ';';
  Aranan := ';' + Klasor + ';';
  P := Pos(Uppercase(Aranan), Uppercase(YeniPath));
  while P > 0 do
  begin
    Delete(YeniPath, P, Length(Klasor) + 1);
    P := Pos(Uppercase(Aranan), Uppercase(YeniPath));
  end;

  if (Length(YeniPath) > 0) and (YeniPath[1] = ';') then
    Delete(YeniPath, 1, 1);
  if (Length(YeniPath) > 0) and (YeniPath[Length(YeniPath)] = ';') then
    Delete(YeniPath, Length(YeniPath), 1);

  RegWriteStringValue(HKCU, EnvKey, 'Path', YeniPath);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('patheklemek') then
    PathEkle(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    PathSil(ExpandConstant('{app}'));
end;
