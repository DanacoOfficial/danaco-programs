#!/bin/bash
# skill: adb · danaco-id: danaco-id-0930 · program: adb · plik: scripts/kontrola-apk.sh
# Kontrola APK przed wydaniem: metadane, uprawnienia wymagające uzasadnienia, debuggable, podpis i certyfikat,
# wyrównanie 4 B i 16 KB, segmenty ELF bibliotek .so (strony 16 KB), największe pliki. Kod: 0 bez błędów, 1 błędy.
set -uo pipefail
apk=${1:?użycie: kontrola-apk.sh plik.apk}
B=/danaco-nexus/danaco-programs/code/android/sdk/build-tools/36.0.0
export JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21
bledy=0
bad=$("$B/aapt2" dump badging "$apk" 2>/dev/null)
echo "$bad" | /usr/bin/grep -E "^package:|^minSdkVersion|^targetSdkVersion|^native-code" | sed 's/^/  /'
if echo "$bad" | /usr/bin/grep -q "^application-debuggable"; then echo "BŁĄD: application-debuggable (wersja debug)"; bledy=1; fi
NIEBEZP='READ_CONTACTS|WRITE_CONTACTS|ACCESS_FINE_LOCATION|ACCESS_COARSE_LOCATION|ACCESS_BACKGROUND_LOCATION|RECORD_AUDIO|CAMERA|READ_SMS|SEND_SMS|RECEIVE_SMS|READ_CALL_LOG|CALL_PHONE|READ_PHONE_STATE|READ_EXTERNAL_STORAGE|WRITE_EXTERNAL_STORAGE|READ_MEDIA_IMAGES|READ_MEDIA_VIDEO|BODY_SENSORS|POST_NOTIFICATIONS|MANAGE_EXTERNAL_STORAGE|QUERY_ALL_PACKAGES|REQUEST_INSTALL_PACKAGES|SYSTEM_ALERT_WINDOW'
np=$(echo "$bad" | /usr/bin/grep -oE "uses-permission: name='[^']+'" | /usr/bin/grep -oE "($NIEBEZP)" | sort -u | tr '\n' ' ')
[ -n "$np" ] && echo "UWAGA: uprawnienia wymagające uzasadnienia: $np"
sig=$("$B/apksigner" verify --print-certs -v "$apk" 2>&1)
if echo "$sig" | /usr/bin/grep -q "^Verifies"; then
  echo "  podpis: $(echo "$sig" | /usr/bin/grep -E '^Verified using v[0-9.]+ .*true' | /usr/bin/grep -oE 'v[0-9.]+' | sort -u | tr '\n' ' ')"
  echo "  $(echo "$sig" | /usr/bin/grep -m1 'certificate DN')"
  echo "  $(echo "$sig" | /usr/bin/grep -m1 'certificate SHA-256 digest')"
  echo "$sig" | /usr/bin/grep -q "CN=Android Debug" && { echo "BŁĄD: podpis kluczem debug"; bledy=1; }
else
  echo "BŁĄD: APK niepodpisany lub podpis niepoprawny: $(echo "$sig" | /usr/bin/grep -m1 -E 'ERROR|DOES NOT VERIFY')"; bledy=1
fi
"$B/zipalign" -c 4 "$apk" >/dev/null 2>&1 && echo "  zipalign 4 B: OK" || { echo "BŁĄD: zipalign 4 B"; bledy=1; }
lista=$(unzip -l "$apk")
if echo "$lista" | /usr/bin/grep -qE 'lib/(arm64-v8a|x86_64)/.*\.so$'; then
  "$B/zipalign" -c -P 16 4 "$apk" >/dev/null 2>&1 && echo "  zipalign 16 KB: OK" || { echo "BŁĄD: .so niewyrównane do 16 KB w archiwum"; bledy=1; }
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/apk.XXXXXX")
  unzip -q -o "$apk" 'lib/arm64-v8a/*.so' 'lib/x86_64/*.so' -d "$tmp" 2>/dev/null
  while IFS= read -r so; do
    min=$(readelf -lW "$so" | awk '/LOAD/{print strtonum($NF)}' | sort -n | head -1)
    if [ "${min:-0}" -lt 16384 ]; then echo "BŁĄD: ${so#$tmp/} segment LOAD wyrównany do $min B (< 16 KB)"; bledy=1; fi
  done < <(find "$tmp" -name '*.so')
  rm -r "$tmp" >/dev/null 2>&1
fi
echo "  największe pliki (po rozpakowaniu):"; echo "$lista" | sort -k1 -n -r | sed -n '2,6p' | awk '{printf "    %8.1f MB  %s\n", $1/1048576, $4}'
exit $bledy
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
