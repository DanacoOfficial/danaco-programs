---
name: maszyna-windows-arm
description: "Windows 11 ARM64 w puli windows-arm Danaco (QEMU aarch64 w emulacji TCG, jedna maszyna, kolejka z priorytetami, jednorazowa sesja z czystego wzorca) do uruchamiania i testów programów ARM64 zbudowanych krzyżowo w puli windows: .NET win-arm64, Rust aarch64-pc-windows-msvc, Go windows-arm64, instalatory. Konto z uprawnieniami administratora, PowerShell przez ssh, przesyłanie plików i pobieranie wyników, pulpit, zrzuty ekranu, mysz i klawiatura. Użyj, gdy program trzeba uruchomić albo przetestować na Windows ARM64; do budowy użyj maszyna-windows."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie danaco-vm; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1312
  program: danaco-vm
  dziedzina: testy
  plik: SKILL.md
  przepisy: bez-uruchomienia
  pool: "windows-arm"
  system: "Windows 11 ARM64"
  vm_description: "Windows 11 ARM64 z uprawnieniami administratora w emulacji QEMU do uruchamiania i testów programów ARM64 zbudowanych krzyżowo: PowerShell, pulpit, zrzuty ekranu, mysz i klawiatura."
---

# maszyna-windows-arm: Windows 11 ARM64

Pula `windows-arm` usługi `danaco-vm-broker` uruchamia Windows 11 ARM64 w `qemu-system-aarch64` z emulacją TCG (16 vCPU, 16 GB, UEFI, swtpm), bo serwer jest x86_64 i nie ma KVM dla ARM64. Ma jedno gniazdo i jeden wzorzec tylko do odczytu; po `stop` warstwa sesji znika.

Stan: wzorzec puli nie jest jeszcze zbudowany (procedura: `/danaco-nexus/danaco-config/danaco-server-config/vm/windows-arm/README.md`). Do tego czasu `start` kończy się błędem.

Skill ogólny wszystkich maszyn (kolejka, role, zasady): `maszyny-wirtualne`. Skill puli x64: `maszyna-windows`.

## Zasady, które zmieniają sposób pracy

- Emulacja jest wielokrotnie wolniejsza od puli `windows`. Programy buduj krzyżowo w puli `windows` (`dotnet publish -r win-arm64`, `cargo build --target aarch64-pc-windows-msvc`, `GOOS=windows GOARCH=arm64`), a tu tylko je uruchamiaj.
- Start sesji trwa do 30 minut (`start_s` 1800), dopóki wzorzec nie ma zapisanego stanu uruchomionego systemu (`stan.bin`).
- Jedno gniazdo: gdy zajęte, `start` czeka w kolejce. Limity: sesja 6 h, jedno polecenie 4 h.
- Wszystko, czego nie pobierzesz przed `stop`, przepada.

## Polecenia

Polecenie `danaco-vm windows-arm <op>` ma te same operacje i parametry co `danaco-vm windows <op>` (skill `maszyna-windows`): `start`, `stop`, `stan`, `kolejka`, `przeslij`, `przeslij-program`, `ssh`, `pobierz`, `ekran`, `vnc`, `migawka`, `wzorzec-aktualizuj`, `wzorzec-zatwierdz`, `wzorzec-odrzuc`, `sumy-wzorca`.
