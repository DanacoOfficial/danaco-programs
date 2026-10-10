# skill: glitchtip-manage
# danaco-id: danaco-id-0271
# program: glitchtip-manage
# plik: scripts/utworz-projekt.py
# Wejście dla `glitchtip-manage shell`: organizacja, projekt i klucz DSN bez kreatora WWW.
# Nazwy z zmiennych GT_ORGANIZACJA i GT_PROJEKT; wypisuje wiersz „DSN <adres>”.
import os
from urllib.parse import urlparse

from apps.organizations_ext.models import Organization
from apps.projects.models import Project, ProjectKey

nazwa_org = os.environ.get("GT_ORGANIZACJA", "danaco")
nazwa_proj = os.environ.get("GT_PROJEKT", "aplikacja")
org, _ = Organization.objects.get_or_create(name=nazwa_org, slug=nazwa_org)
proj, _ = Project.objects.get_or_create(name=nazwa_proj, slug=nazwa_proj, organization=org)
klucz, _ = ProjectKey.objects.get_or_create(project=proj)
adres = urlparse(os.environ["GLITCHTIP_DOMAIN"])
print(f"DSN {adres.scheme}://{klucz.public_key.hex}@{adres.netloc}/{proj.id}")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `glitchtip-manage` · danaco-id-0271 · plik `scripts/utworz-projekt.py`
