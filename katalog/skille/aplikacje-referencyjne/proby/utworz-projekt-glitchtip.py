#!/usr/bin/env python3
# Uruchamiane przez: glitchtip-manage shell < utworz-projekt-glitchtip.py
# (albo shell -c "$(cat utworz-projekt-glitchtip.py)")
# Tworzy minimalna organizacje/projekt/klucz DSN do wyslania testowego
# zdarzenia Sentry-compatible bez przechodzenia przez kreator WWW.
from apps.organizations_ext.models import Organization
from apps.projects.models import Project, ProjectKey

org, _ = Organization.objects.get_or_create(name="nexus-test", slug="nexus-test")
proj, _ = Project.objects.get_or_create(name="faktury-nexus", slug="faktury-nexus", organization=org)
key, created = ProjectKey.objects.get_or_create(project=proj)
print("DSN_PUBLIC_KEY=" + str(key.public_key))
print("PROJECT_ID=" + str(proj.id))
