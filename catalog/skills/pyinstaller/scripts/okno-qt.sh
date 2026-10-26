#!/usr/bin/env bash
# skill: pyinstaller
# danaco-id: danaco-id-0829
# program: pyinstaller
# plik: scripts/okno-qt.sh
# Użycie: okno-qt.sh [PLIK]   (domyślnie okno.py)
# Zapisuje najmniejszą aplikację PySide6, która bez ekranu klika dwa razy przycisk i wypisuje wynik.
set -euo pipefail
plik="${1:-okno.py}"
cat > "$plik" <<'EOF'
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QPushButton

app = QApplication(sys.argv)
przycisk = QPushButton("Kliknij")
licznik = []
przycisk.clicked.connect(lambda: licznik.append(1))
przycisk.click()
przycisk.click()
print("kliknięć:", len(licznik))
EOF
echo "zapisano $plik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyinstaller` · danaco-id-0829 · plik `scripts/okno-qt.sh`
