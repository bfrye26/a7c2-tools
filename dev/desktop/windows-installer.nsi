; Unofficial English-interface fork installer. Build with:
;   makensis /DAPP_DIR=... /DOUT_FILE=... windows-installer.nsi
Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"

!ifndef APP_DIR
  !define APP_DIR "..\..\dist\A7C2Tools"
!endif
!ifndef OUT_FILE
  !define OUT_FILE "A7C2Tools-English-3.11-setup.exe"
!endif
!ifndef ICON_FILE
  !define ICON_FILE "..\..\src\desktopapp\assets\mark.ico"
!endif

Name "A7C II Tools (English fork)"
OutFile "${OUT_FILE}"
InstallDir "$LOCALAPPDATA\Programs\A7C2Tools-English"
InstallDirRegKey HKCU "Software\A7C2ToolsEnglish" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
BrandingText "Unofficial English-interface fork · not affiliated with Sony"

!define MUI_ABORTWARNING
!define MUI_ICON "${ICON_FILE}"
!define MUI_UNICON "${ICON_FILE}"
!define MUI_WELCOMEPAGE_TITLE "A7C II Tools — English interface"
!define MUI_WELCOMEPAGE_TEXT "This installs the unofficial English-interface fork of QAQLeonard's A7C II Tools for the Sony A7C II (ILCE-7CM2) on firmware 2.01.$\r$\n$\r$\nCamera modifications can brick the camera, and recovery is not guaranteed. Use only a camera you lawfully own. This build is free, noncommercial and not affiliated with Sony or the upstream author.$\r$\n$\r$\nRead the full risk notice in the app on first launch."

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${APP_DIR}\LICENSE"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\A7C2Tools.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Launch A7C II Tools (English)"
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "SimpChinese"

VIProductVersion "3.11.1.0"
VIAddVersionKey "ProductName" "A7C II Tools (English fork)"
VIAddVersionKey "FileDescription" "Unofficial English-interface installer"
VIAddVersionKey "FileVersion" "3.11 English preview 1"
VIAddVersionKey "ProductVersion" "3.11 English preview 1"
VIAddVersionKey "LegalCopyright" "PolyForm Noncommercial 1.0.0; upstream code (c) QAQLeonard"
VIAddVersionKey "CompanyName" "Unofficial community fork"

LangString DESC_CORE ${LANG_ENGLISH} "The English-interface desktop app, default six looks, SSH helper, ExifTool and Windows driver helper."
LangString DESC_CORE ${LANG_SIMPCHINESE} "英文界面桌面程序、内置六款外观、SSH 辅助程序、ExifTool 和 Windows 驱动辅助工具。"
LangString DESC_DESKTOP ${LANG_ENGLISH} "Create a desktop shortcut."
LangString DESC_DESKTOP ${LANG_SIMPCHINESE} "创建桌面快捷方式。"

Section "A7C II Tools (English fork)" SEC_CORE
  SectionIn RO
  SetOutPath "$INSTDIR"
  File /r "${APP_DIR}\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"

  CreateDirectory "$SMPROGRAMS\A7C II Tools (English)"
  CreateShortCut "$SMPROGRAMS\A7C II Tools (English)\A7C II Tools (English).lnk" "$INSTDIR\A7C2Tools.exe"
  CreateShortCut "$SMPROGRAMS\A7C II Tools (English)\Uninstall.lnk" "$INSTDIR\Uninstall.exe"

  WriteRegStr HKCU "Software\A7C2ToolsEnglish" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "DisplayName" "A7C II Tools (English fork)"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "DisplayVersion" "3.11 English preview 1"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "Publisher" "Unofficial community fork (bfrye26)"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "DisplayIcon" "$INSTDIR\A7C2Tools.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish" "NoRepair" 1
SectionEnd

Section "Desktop shortcut" SEC_DESKTOP
  CreateShortCut "$DESKTOP\A7C II Tools (English).lnk" "$INSTDIR\A7C2Tools.exe"
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_CORE} $(DESC_CORE)
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_DESKTOP} $(DESC_DESKTOP)
!insertmacro MUI_FUNCTION_DESCRIPTION_END

Section "Uninstall"
  Delete "$DESKTOP\A7C II Tools (English).lnk"
  RMDir /r "$SMPROGRAMS\A7C II Tools (English)"
  RMDir /r "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\A7C2ToolsEnglish"
  DeleteRegKey HKCU "Software\A7C2ToolsEnglish"
SectionEnd
