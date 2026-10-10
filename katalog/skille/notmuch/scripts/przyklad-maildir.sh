#!/usr/bin/env bash
# skill: notmuch
# danaco-id: danaco-id-0313
# program: notmuch
# plik: scripts/przyklad-maildir.sh
# Tworzy w bieżącym katalogu próbny Maildir (poczta/) z trzema wiadomościami: dwie w jednym wątku
# (In-Reply-To), jedna osobna z polskim tematem, oraz plik nm-config dla NOTMUCH_CONFIG.
# Użycie: przyklad-maildir.sh   (potem: export NOTMUCH_CONFIG=$PWD/nm-config; notmuch new)
set -euo pipefail
mkdir -p poczta/cur poczta/new poczta/tmp
cat > poczta/cur/1001.proba:2,S <<'KONIEC'
From: Jan Kowalski <jan.kowalski@przyklad.pl>
To: Biuro <biuro@danaco.test>
Subject: Faktura za wrzesień
Date: Thu, 01 Oct 2026 09:00:00 +0200
Message-ID: <faktura-1@przyklad.pl>
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

Dzień dobry, w załączeniu faktura FV/9/2026 na kwotę 1230,00 zł.
KONIEC
cat > poczta/new/1002.proba <<'KONIEC'
From: Anna Nowak <anna.nowak@klient.pl>
To: Jan Kowalski <jan.kowalski@przyklad.pl>
Cc: Biuro <biuro@danaco.test>
Subject: Re: Faktura za wrzesień
Date: Fri, 02 Oct 2026 11:30:00 +0200
Message-ID: <odp-1@klient.pl>
In-Reply-To: <faktura-1@przyklad.pl>
References: <faktura-1@przyklad.pl>
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

Dziękuję, płatność zlecona.
KONIEC
cat > poczta/new/1003.proba <<'KONIEC'
From: Ewa Zielińska <ewa@sklep-laka.pl>
To: Biuro <biuro@danaco.test>
Subject: =?UTF-8?B?WmFweXRhbmllIG8gb2ZlcnTEmSBzdHJvbnk=?=
Date: Mon, 05 Oct 2026 08:15:00 +0200
Message-ID: <oferta-7@sklep-laka.pl>
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

Prosimy o wycenę sklepu internetowego z płatnościami.
KONIEC
cat > nm-config <<KONIEC
[database]
path=$PWD/poczta
[user]
name=Biuro
primary_email=biuro@danaco.test
[new]
tags=inbox;unread;
[maildir]
synchronize_flags=true
KONIEC
echo "maildir gotowy: 3 wiadomości"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `notmuch` · danaco-id-0313 · plik `scripts/przyklad-maildir.sh`
