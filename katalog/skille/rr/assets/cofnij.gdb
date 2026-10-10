# skill: rr
# danaco-id: danaco-id-0852
# program: rr
# plik: assets/cofnij.gdb
# Polecenia gdb dla scripts/nagraj-i-cofnij.sh: stop na return, cofnięcie do ostatniego zapisu licznika.
break licznik.c:11
continue
watch -l licznik
reverse-continue
bt 2
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rr` · danaco-id-0852 · plik `assets/cofnij.gdb`
