; skill: makensis · danaco-id-0780 · program: makensis · plik: assets/setup.nsi
; Instalator wzorcowy: Modern UI po polsku, wersja z -DWERSJA, wpis w Dodaj/Usuń programy, deinstalator.
Unicode true
!include "MUI2.nsh"

!ifndef WERSJA
  !define WERSJA "0.0.0"
!endif
!define KLUCZ "Software\Microsoft\Windows\CurrentVersion\Uninstall\Faktury"

Name "Faktury ${WERSJA}"
OutFile "faktury-${WERSJA}-setup.exe"
InstallDir "$PROGRAMFILES64\Faktury"
RequestExecutionLevel admin

!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Polish"

Section "Program"
  SetOutPath "$INSTDIR"
  File "faktury.exe"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKLM "${KLUCZ}" "DisplayName" "Faktury"
  WriteRegStr HKLM "${KLUCZ}" "DisplayVersion" "${WERSJA}"
  WriteRegStr HKLM "${KLUCZ}" "UninstallString" '"$INSTDIR\uninstall.exe"'
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\faktury.exe"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKLM "${KLUCZ}"
SectionEnd

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
