---
skill: symfony
danaco-id: danaco-id-1112
program: symfony
plik: references/projekt-i-produkcja.md
temat: "Encje Doctrine z walidacją, migracje, testy funkcjonalne PHPUnit, produkcja i FrankenPHP w trybie worker z pomiarami, diagnostyka projektu"
---

# Projekt Symfony od encji do produkcji

Kiedy czytać ten plik: gdy projekt dostaje encje i bazę, gdy piszesz testy funkcjonalne, przed
wdrożeniem produkcyjnym i przed włączeniem trybu worker FrankenPHP.

## Zasady dobrego projektu

1. Encje z ograniczeniami w bazie (`UniqueConstraint`, typy, długości) i walidacją (`Assert\…`) —
   formularz pokaże błąd, baza go nie przepuści.
2. Każda zmiana encji: `doctrine:migrations:diff`, przejrzana migracja w repozytorium,
   `doctrine:schema:validate` → „in sync”.
3. `lint:container` i testy po każdej zmianie, `check:security` w CI.
4. Doctrine trzyma `DECIMAL` jako `string` — nie konwertuj na `float`.

## Encja, migracja, kontroler

```php
#[ORM\Entity(repositoryClass: ProduktRepository::class)]
#[ORM\UniqueConstraint(name: 'uniq_produkt_nazwa', columns: ['nazwa'])]
class Produkt
{
    #[ORM\Id, ORM\GeneratedValue, ORM\Column] private ?int $id = null;
    #[ORM\Column(length: 200)] #[Assert\NotBlank, Assert\Length(max: 200)] private string $nazwa = '';
    #[ORM\Column(type: Types::DECIMAL, precision: 10, scale: 2)] #[Assert\PositiveOrZero] private string $cena = '0.00';
}
```

```bash
php bin/console doctrine:migrations:diff -n && php bin/console doctrine:migrations:migrate -n
php bin/console doctrine:schema:validate
php bin/console debug:router | grep produkty
```

`make:entity` i `make:crud` pytają interaktywnie — w automatyzacji pisz klasy wprost.

## Testy funkcjonalne

```php
final class ProduktTest extends WebTestCase
{
    public function testListaProduktow(): void
    {
        $client = static::createClient();
        $em = static::getContainer()->get(EntityManagerInterface::class);
        $t = new SchemaTool($em); $meta = $em->getMetadataFactory()->getAllMetadata();
        $t->dropSchema($meta); $t->createSchema($meta);
        $em->persist((new Produkt())->setNazwa('Aroma 3000')->setCena('1299.00')); $em->flush();
        $client->request('GET', '/produkty');
        self::assertResponseIsSuccessful();
    }
}
```

Baza testowa: `printf 'DATABASE_URL="sqlite:///%%kernel.project_dir%%/var/test.db"\n' > .env.test.local`,
potem `php bin/phpunit` (próba 02.10.2026: 2 testy, 0,5 s). SQLite nie trzyma skali `DECIMAL` —
testy kwot na PostgreSQL albo kwoty w groszach.

## Produkcja i FrankenPHP

```bash
composer dump-env prod
APP_ENV=prod APP_DEBUG=0 php bin/console cache:clear
frankenphp php-server --listen 127.0.0.1:PORT --root public                               # klasyczny
frankenphp php-server --listen 127.0.0.1:PORT --root public --worker public/index.php,4   # worker
```

| `/produkty` (Doctrine, SQLite), k6 8×6 s, 02.10.2026 | Średni czas | p95 | Żądania/s |
|---|---|---|---|
| klasyczny | 5,15 ms | 12,15 ms | 1 536 |
| worker ×4 | 0,36 ms | 0,53 ms | 21 431 |

`symfony/runtime` w Symfony 8 wykrywa FrankenPHP (`FRANKENPHP_WORKER`) i używa
`FrankenPhpWorkerRunner` bez dodatkowego pakietu. Restart pracownika po `FRANKENPHP_LOOP_MAX`
żądaniach (domyślnie 500); `FRANKENPHP_RESET_KERNEL=1` klonuje jądro po każdym żądaniu (bezpieczniej
dla serwisów ze stanem, wolniej). Przed włączeniem przejrzyj serwisy pod kątem stanu żądania
(właściwości z danymi użytkownika, pola statyczne) i uruchom testy w trybie worker.

## Diagnostyka projektu

```bash
php bin/console about
php bin/console lint:yaml config
php bin/console debug:container --env-vars
php bin/console debug:config doctrine
```

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `new` brak `bin/console`, kod 0 | stara gałąź blokowana przez audyt Composera | `--version=stable` albo `lts` |
| błąd połączenia z bazą przy `doctrine:*` | domyślne `DATABASE_URL` | `.env.local` z właściwym adresem |
| `schema:validate` — not in sync | brak migracji po zmianie encji | `migrations:diff` i `migrate` |
| kwoty bez groszy | SQLite i `DECIMAL` | PostgreSQL albo grosze w `int` |
| dane jednego użytkownika u drugiego (worker) | stan w serwisach | `FRANKENPHP_RESET_KERNEL=1` albo poprawka serwisu |
| `check:security` bez sieci pada | brak cache bazy podatności | `--update-cache` wcześniej, potem `--local` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `symfony` · danaco-id-1112 · plik `references/projekt-i-produkcja.md`
