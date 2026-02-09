; NSIS Installer Script for Tidal Downloader
; Creates installer with desktop shortcut

!include "MUI2.nsh"

; Name and file
Name "Tidal Album Downloader"
OutFile "TidalDownloader-Setup.exe"

; Default installation folder
InstallDir "$PROGRAMFILES\TidalDownloader"

; Request application privileges for Windows Vista+
RequestExecutionLevel admin

; MUI Settings
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; Language
!insertmacro MUI_LANGUAGE "English"

; Installer sections
Section "Install"
    SetOutPath "$INSTDIR"
    
    ; Copy executable
    File "dist\TidalDownloader.exe"
    
    ; Create Start Menu shortcut
    CreateDirectory "$SMPROGRAMS\TidalDownloader"
    CreateShortcut "$SMPROGRAMS\TidalDownloader\Tidal Downloader.lnk" "$INSTDIR\TidalDownloader.exe" "" "$INSTDIR\TidalDownloader.exe" 0
    CreateShortcut "$SMPROGRAMS\TidalDownloader\Uninstall.lnk" "$INSTDIR\uninstall.exe" "" "$INSTDIR\uninstall.exe" 0
    
    ; Create Desktop shortcut
    CreateShortcut "$DESKTOP\Tidal Downloader.lnk" "$INSTDIR\TidalDownloader.exe" "" "$INSTDIR\TidalDownloader.exe" 0
    
    ; Create uninstaller
    WriteUninstaller "$INSTDIR\uninstall.exe"
    
    ; Add to Add/Remove Programs
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\TidalDownloader" \
                     "DisplayName" "Tidal Album Downloader"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\TidalDownloader" \
                     "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\TidalDownloader" \
                     "InstallLocation" "$INSTDIR"
SectionEnd

; Uninstaller section
Section "Uninstall"
    Delete "$INSTDIR\TidalDownloader.exe"
    Delete "$INSTDIR\uninstall.exe"
    RMDir "$INSTDIR"
    
    Delete "$SMPROGRAMS\TidalDownloader\Tidal Downloader.lnk"
    Delete "$SMPROGRAMS\TidalDownloader\Uninstall.lnk"
    RMDir "$SMPROGRAMS\TidalDownloader"
    
    Delete "$DESKTOP\Tidal Downloader.lnk"
    
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\TidalDownloader"
SectionEnd
