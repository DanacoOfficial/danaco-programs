# Materiały uzupełniające — tlumaczenie-maszynowe

## madlad — pełna weryfikacja obsługiwanych kodów językowych

Sprawdzone bezpośrednio na serwerze (`shared_vocabulary.json` modelu, bez ładowania samego modelu —
operacja natychmiastowa, nie wymaga `flock`):

```
python3 -c "
import json
d = json.load(open('/danaco-nexus/danaco-programs/modele/dokumenty/madlad400-3b-mt-ct2-int8/shared_vocabulary.json'))
tokens = d if isinstance(d, list) else list(d.keys())
langs = sorted(set(t[2:-1] for t in tokens if t.startswith('<2') and t.endswith('>')))
print(KOD in langs)   # KOD = kod jezyka ISO 639-1/639-3 do sprawdzenia
"
```

Wynik: **493 tokeny `<2xx>` razem**, z czego **419 to proste kody 2–3-znakowe** (reszta to warianty
skryptu/regionu tego samego języka, np. warianty chińskiego pismem uproszczonym/tradycyjnym, albo
warianty portugalskiego brazylijskiego/europejskiego zapisane jako przyrostki takie jak `CA`/`IR`/
`NL`/`RU`/`ZW` doklejone do głównego kodu w innych tokenach niż proste 2–3-znakowe).

Potwierdzone obecne kody (test bezpośredni, nie zgadywanie): `pl`, `en`, `de`, `fr`, `es`, `it`,
`uk`, `ru`, `cs`, `sk`, `lt`, `lv`, `zh`, `ja`, `ko`, `ar`, `he`, `tr`, `nl`, `sv`, `fi`, `ro`, `bg`,
`hr`, `sl`, `hu`, `el`, `da`, `no`, `et`, `vi`, `th`, `hi`, `fa`, `sw`, `yo`, `zu`, `ha` — czyli
wszystkie główne języki europejskie, najważniejsze azjatyckie i przedstawiciele afrykańskich.

Pełna lista 419 prostych kodów (posortowana alfabetycznie), do skopiowania do skryptu walidującego
`--na` przed wywołaniem `madlad` w automatycznym potoku:

```
abt,ace,acf,ada,adh,ady,af,agr,ahk,ak,akb,alt,alz,am,amu,an,ang,ann,ape,ar,arn,ary,arz,as,av,awa,
ay,az,ba,ban,bar,bas,bbc,bci,be,ber,bew,bg,bgp,bho,bi,bik,bim,bjn,bm,bn,bo,bqc,br,bru,brx,bs,bts,
btx,bua,bug,bum,bus,bzj,ca,cab,cac,cak,cbk,cce,ce,ceb,cfm,ch,chk,chm,chr,ckb,cnh,co,crh,crs,cs,ctu,
cuk,cv,cy,da,de,din,dje,djk,dln,doi,dov,dtp,dv,dwr,dyu,dz,ee,el,emp,en,enq,eo,es,et,eu,fa,ff,ffm,fi,
fil,fip,fj,fo,fon,fr,frp,fur,fuv,fy,ga,gag,gbm,gd,gl,gn,gof,gom,gor,grc,gsw,gu,gub,guc,guh,gui,gv,
gvl,gym,ha,haw,he,hi,hif,hil,hmn,hne,ho,hr,ht,hu,hui,hus,hvn,hy,iba,ibb,id,ify,ig,ilo,inb,io,is,iso,
it,iu,ium,izz,ja,jac,jam,jiv,jv,jvn,ka,kaa,kac,kbd,kbp,kek,kg,kha,kj,kjg,kjh,kk,kl,km,kmb,kn,knj,ko,
koi,kos,kr,krc,kri,ks,ksd,ksw,ktu,ku,kum,kv,kw,kwi,ky,la,laj,lb,lg,lhu,li,lij,lmo,ln,lo,lrc,lt,ltg,
lu,lus,lv,mad,mag,mai,mak,mam,mas,maz,mbt,mdf,meo,meu,mfe,mg,mgh,mh,mi,min,miq,mk,mkn,ml,mn,mni,mps,
mqy,mr,mrj,mrw,ms,msb,msi,msm,mt,mwl,my,myv,nds,ne,new,ngu,nhe,nia,nij,niq,nl,nn,nnb,no,noa,nog,nr,
nso,nus,nut,nv,ny,nyu,nzi,oc,oj,om,or,os,otq,pa,pag,pap,pau,pck,pis,pl,pon,ppk,prs,ps,pt,qu,qub,quc,
quf,quh,qup,quy,qvc,qvi,qvz,qxr,raj,rcf,rki,rm,rmc,rn,ro,rom,ru,rw,rwo,sa,sah,sc,scn,sd,sda,se,seh,
sg,sh,shn,shp,si,sja,sk,skr,sl,sm,smt,sn,so,spp,sq,sr,srm,srn,ss,st,stq,su,sus,suz,sv,sw,sxn,syr,
szl,ta,tab,taj,taq,tbz,tca,tcy,tdx,te,teo,tet,tg,th,ti,tiv,tk,tks,tlh,tll,tn,to,toj,tr,trp,ts,tsc,
tsg,tt,tuc,tvl,twu,tyv,tyz,tzh,tzj,tzm,tzo,ubu,udm,ug,uk,ur,uz,ve,vec,vi,wa,wal,war,wo,wuu,xal,xh,
yap,yi,yo,yua,zap,zh,zne,zu,zza
```

## Wykrywanie duplikacji zdań w wyniku madlad — pełny skrypt

Rozszerzona wersja heurystyki z `SKILL.md` sekcja 7, licząca też stosunek długości (dla dłuższych
tekstów duplikacja bywa tylko częściowa, nie dokładnie połowa/połowa):

```python
import sys, difflib

def podejrzana_duplikacja(linia: str, prog: float = 0.6) -> bool:
    """Zwraca True, jesli druga polowa linii jest bardzo podobna do pierwszej -
    typowy wzorzec zaobserwowanej duplikacji madlad."""
    n = len(linia)
    if n < 20:
        return False
    polowa = n // 2
    a, b = linia[:polowa].strip(), linia[polowa:].strip()
    podobienstwo = difflib.SequenceMatcher(None, a, b).ratio()
    return podobienstwo > prog

for i, linia in enumerate(open(sys.argv[1], encoding="utf-8")):
    if podejrzana_duplikacja(linia.rstrip("\n")):
        print(f"linia {i}: mozliwa duplikacja -> {linia.rstrip()}")
```

Użycie: `python3 wykryj_duplikacje.py wynik-madlad.txt`.

## translateLocally / Bergamot — format modeli i warianty kwantyzacji

Katalog modelu (`/danaco-nexus/danaco-programs/modele/dokumenty/bergamot/translateLocally/enpl.student.tiny11...`)
zawiera m.in.:

| Plik | Znaczenie |
|---|---|
| `model.intgemm.alphas.bin` | wagi sieci skwantyzowane do 8-bit z metodą `intgemm` (szybka inferencja CPU x86) |
| `lex.s2t.bin` | leksykon skrótowy słowo-źródłowe → słowo-docelowe, przyspiesza dekodowanie |
| `vocab.plen.spm` | model SentencePiece wspólny dla pary językowej |
| `config.intgemm8bitalpha.yml` | konfiguracja marian-nmt opisująca dokładnie ten wariant kwantyzacji |
| `model_info.json` | opis pary językowej i typu modelu (`tiny`) — czytelny dla człowieka |
| `catalog-entry.yml` | **źródło prawdy o licencji** tego konkretnego modelu (patrz `SKILL.md` sekcja 8) |
| `speed.cpu.intgemm8bitalpha.sh` | skrypt referencyjny benchmarku upstream (nieużywany bezpośrednio przez `translateLocally`, ale dokumentuje, jak twórcy modelu mierzyli wydajność) |

„tiny11” w nazwie oznacza wariant architektury (11 warstw enkodera+dekodera w konfiguracji
najmniejszego, najszybszego wariantu Bergamota) — to właśnie ta kompresja tłumaczy zarówno
ekstremalną szybkość (sekcja 5 `SKILL.md`), jak i occasional błędy gramatyczne widoczne w testach
(przykład „in urgently” w przepisie 5.7) — większe warianty (`base`, `student` bez `tiny`) dałyby
lepszą jakość kosztem szybkości, ale **nie są zainstalowane na tym serwerze** — tylko `tiny11` dla
obu kierunków en↔pl.
