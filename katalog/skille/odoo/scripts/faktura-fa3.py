# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/faktura-fa3.py
# Zakłada firmę, nabywcę i fakturę sprzedaży z VAT 23%, księguje ją i zapisuje XML FA(3) do pliku z FA3_PLIK (domyślnie fa3.xml).
# Użycie: FA3_PLIK=fa3.xml odoo shell -c odoo.conf -d BAZA --no-http < faktura-fa3.py   (baza z modułem l10n_pl i krajem firmy PL)
# NIP-y w przykładzie mają poprawne cyfry kontrolne; base_vat sprawdza numer przy zapisie partnera. Bez env.cr.commit() zmiany przepadają.
import os

firma = env.company
polska = env.ref("base.pl").id
firma.partner_id.write({
    "name": "Danaco Próba Sp. z o.o.", "vat": "PL5260250274",
    "street": "ul. Prosta 1", "city": "Warszawa", "zip": "00-001", "country_id": polska,
})
klient = env["res.partner"].create({
    "name": "Klient Testowy S.A.", "is_company": True, "vat": "PL1234567883",
    "street": "ul. Piotrkowska 100", "city": "Łódź", "zip": "90-001", "country_id": polska,
})
vat23 = env["account.tax"].search([
    ("type_tax_use", "=", "sale"), ("amount", "=", 23), ("company_id", "=", firma.id),
], limit=1)
faktura = env["account.move"].create({
    "move_type": "out_invoice",
    "partner_id": klient.id,
    "invoice_line_ids": [(0, 0, {
        "name": "Wdrożenie systemu", "quantity": 1, "price_unit": 1000.0, "tax_ids": [(6, 0, vat23.ids)],
    })],
})
faktura.action_post()
braki = faktura._l10n_pl_edi_check_mandatory_fields()
plik = os.environ.get("FA3_PLIK", "fa3.xml")
with open(plik, "w", encoding="utf-8") as wyjscie:
    wyjscie.write(faktura._l10n_pl_edi_render_xml())
env.cr.commit()
print("FAKTURA", faktura.name, faktura.amount_untaxed, faktura.amount_tax, faktura.amount_total, "braki:", braki)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/faktura-fa3.py`
