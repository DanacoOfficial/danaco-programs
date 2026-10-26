#!/usr/bin/env bash
# skill: copy-ton
# danaco-id: danaco-id-0386
# program: copy-ton
# plik: scripts/przyklady-tekstow.sh
# Tworzy w bieżącym katalogu teksty próbne biura rachunkowego w trzech wersjach oraz trzy warianty nagłówka:
# opis-uslugi.txt (przed redakcją), opis-uslugi-po.txt (po redakcji stylu), opis-uslugi-przyjazny.txt (ton przyjazny)
# i warianty.txt (jeden wariant nagłówka w wierszu).
cat > opis-uslugi.txt <<'TEKST'
Nasza firma jest dynamicznie rozwijającym się liderem rynku usług księgowych, oferującym kompleksowe rozwiązania w zakresie prowadzenia pełnej księgowości oraz optymalizacji podatkowej dla przedsiębiorstw. W związku z powyższym uprzejmie informujemy, że dokonanie zgłoszenia jest możliwe za pośrednictwem formularza kontaktowego. Dedykowany opiekun zapewnia profesjonalną obsługę na najwyższym poziomie. Gwarantujemy 100% satysfakcji i najniższe ceny na rynku!
TEKST
cat > opis-uslugi-po.txt <<'TEKST'
Prowadzimy księgowość 140 firmom z Krakowa. Rozliczamy VAT, ZUS i płace – Ty zajmujesz się klientami.

Masz jednego opiekuna, który odbiera telefon. Odpowiadamy w ciągu 4 godzin roboczych.

Umów bezpłatną rozmowę – sprawdzimy, ile możesz zaoszczędzić na podatkach.
TEKST
cat > opis-uslugi-przyjazny.txt <<'TEKST'
Papiery? Zostaw je nam. Prowadzimy księgowość 140 firmom z Krakowa, a Ty masz czas na klientów. Masz jednego opiekuna, który odbiera telefon i mówi po ludzku. Odpisujemy w ciągu 4 godzin. Wpadnij na bezpłatną rozmowę – sprawdzimy razem, ile możesz zaoszczędzić.
TEKST
cat > warianty.txt <<'TEKST'
Tylko dziś -50% na wszystko! Kup teraz, zanim znikną.
Odkryj ponadczasową elegancję ręcznie szytych butów.
Uprzejmie informujemy o zmianie regulaminu sklepu.
TEKST
echo "utworzono: opis-uslugi.txt opis-uslugi-po.txt opis-uslugi-przyjazny.txt warianty.txt"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-ton` · danaco-id-0386 · plik `scripts/przyklady-tekstow.sh`
