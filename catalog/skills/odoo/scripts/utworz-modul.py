#!/usr/bin/env python3
# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/utworz-modul.py
"""Tworzy działający moduł Odoo 19 danaco_rabaty z modelem, ograniczeniami, widokiem, uprawnieniami i testami.
Użycie: utworz-modul.py KATALOG_MODULOW   (powstaje KATALOG_MODULOW/danaco_rabaty)
Katalog dodajesz do addons_path w odoo.conf. To wzorzec do przerobienia: nazwę modelu, pola i widok zmień na własne.
Odoo 19: ograniczenia SQL przez models.Constraint, tłumaczone teksty przez self.env._(), widok listy to <list>."""
import sys
from pathlib import Path

PLIKI = {
    "__init__.py": "from . import models\n",
    "__manifest__.py": '''{
    "name": "Rabaty klientów",
    "version": "19.0.1.0.0",
    "summary": "Rabat procentowy przypisany do klienta",
    "author": "Danaco Holding Group Sp. z o.o.",
    "license": "LGPL-3",
    "category": "Sales",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "views/rabat_views.xml",
    ],
    "installable": True,
    "application": False,
}
''',
    "models/__init__.py": "from . import rabat\n",
    "models/rabat.py": '''from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Rabat(models.Model):
    _name = "danaco.rabat"
    _description = "Rabat dla klienta"

    name = fields.Char("Nazwa", required=True)
    partner_id = fields.Many2one("res.partner", "Klient")
    procent = fields.Float("Rabat %")
    kwota = fields.Float("Kwota zamówienia")
    kwota_po_rabacie = fields.Float("Po rabacie", compute="_compute_kwota_po_rabacie", store=True)

    _kwota_dodatnia = models.Constraint("CHECK(kwota >= 0)", "Kwota nie może być ujemna.")

    @api.depends("procent", "kwota")
    def _compute_kwota_po_rabacie(self):
        for rabat in self:
            rabat.kwota_po_rabacie = rabat.kwota * (1 - rabat.procent / 100)

    @api.constrains("procent")
    def _check_procent(self):
        for rabat in self:
            if not 0 <= rabat.procent <= 100:
                raise ValidationError(self.env._("Rabat musi mieścić się w przedziale 0–100%."))
''',
    "security/ir.model.access.csv": (
        "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\n"
        "access_danaco_rabat_user,danaco.rabat.user,model_danaco_rabat,base.group_user,1,1,1,1\n"
    ),
    "views/rabat_views.xml": '''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="danaco_rabat_view_list" model="ir.ui.view">
        <field name="name">danaco.rabat.list</field>
        <field name="model">danaco.rabat</field>
        <field name="arch" type="xml">
            <list editable="bottom">
                <field name="name"/>
                <field name="partner_id"/>
                <field name="procent"/>
                <field name="kwota"/>
                <field name="kwota_po_rabacie"/>
            </list>
        </field>
    </record>

    <record id="danaco_rabat_action" model="ir.actions.act_window">
        <field name="name">Rabaty</field>
        <field name="res_model">danaco.rabat</field>
        <field name="view_mode">list</field>
    </record>

    <menuitem id="danaco_rabat_menu" name="Rabaty" action="danaco_rabat_action" sequence="90"/>
</odoo>
''',
    "tests/__init__.py": "from . import test_rabat\n",
    "tests/test_rabat.py": '''from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestRabat(TransactionCase):
    def test_kwota_po_rabacie(self):
        rabat = self.env["danaco.rabat"].create({"name": "Stały klient", "procent": 10, "kwota": 2500})
        self.assertAlmostEqual(rabat.kwota_po_rabacie, 2250.0)

    def test_procent_poza_zakresem(self):
        with self.assertRaises(ValidationError):
            self.env["danaco.rabat"].create({"name": "Błąd", "procent": 120, "kwota": 100})
''',
}


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: utworz-modul.py KATALOG_MODULOW")
    korzen = Path(sys.argv[1]) / "danaco_rabaty"
    if korzen.exists():
        sys.exit(f"{korzen} już istnieje")
    for sciezka, tresc in PLIKI.items():
        plik = korzen / sciezka
        plik.parent.mkdir(parents=True, exist_ok=True)
        plik.write_text(tresc, encoding="utf-8")
    print(f"moduł zapisany w {korzen} ({len(PLIKI)} plików); dodaj {korzen.parent} do addons_path")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/utworz-modul.py`
