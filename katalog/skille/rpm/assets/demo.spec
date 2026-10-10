# Wzorcowy plik spec (skill rpm, danaco-id-0851): paczka noarch z jednym skryptem w /usr/bin.
Name:           demo
Version:        1.0.0
Release:        1
Summary:        Program przykładowy
License:        MIT
BuildArch:      noarch

%description
Program przykładowy budowany z minimalnego pliku spec.

%install
mkdir -p %{buildroot}%{_bindir}
printf '#!/bin/sh\necho "demo %{version}"\n' > %{buildroot}%{_bindir}/demo
chmod 0755 %{buildroot}%{_bindir}/demo

%post
mkdir -p /var/lib/demo

%files
%{_bindir}/demo

%changelog
* Sat Oct 10 2026 Zespol Danaco <wydania@example.com> - 1.0.0-1
- Pierwsze wydanie
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rpm` · danaco-id-0851 · plik `assets/demo.spec`
