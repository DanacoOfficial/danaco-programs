# Dodatkowe wzorce i narzędzia towarzyszące kotlinc

## Interoperacyjność z Javą w drugą stronę (wywołanie Kotlin z Javy)

Klasy skompilowane przez `kotlinc` są zwykłym bajtkodem JVM — kod Java może je importować i
wywoływać bezpośrednio, z kilkoma niuansami wynikającymi z różnic językowych:

```java
// wywolanie funkcji na najwyzszym poziomie z pliku Model.kt (bez klasy nadrzednej)
// jest widoczne w Javie jako metoda statyczna klasy ModelKt:
ModelKt.main(new String[]{});

// wlasciwosci (val/var) Kotlin generuja standardowe gettery/settery Java:
Klient k = new Klient("Jan", "Warszawa");
String imie = k.getImie();  // nie k.imie — Java nie ma skladni wlasciwosci Kotlin
```

Ta asymetria (Kotlin→Java wymaga znajomości konwencji `NazwaPlikuKt`/`getX()`) jest częstym
źródłem zaskoczenia przy pierwszym mieszaniu obu języków w jednym projekcie — działa w pełni
poprawnie, ale nazwy wygenerowanych elementów różnią się od tego, co widać w źródle Kotlin.

## Adnotacja `@JvmStatic` dla prawdziwie statycznych metod widocznych z Javy

```kotlin
class Licznik {
    companion object {
        @JvmStatic
        fun utworz(x: Int): Licznik = Licznik(x)
    }
}
```

Bez `@JvmStatic`, metoda w `companion object` jest z perspektywy Javy dostępna jako
`Licznik.Companion.utworz(x)` (niewygodne) — z adnotacją staje się prawdziwą metodą statyczną
`Licznik.utworz(x)`, tak jak w kodzie Kotlin (przepis 10 głównego pliku). Istotne wyłącznie, gdy
kod Kotlin ma być używany **z poziomu Javy** w tym samym projekcie — czysto kotlinowy kod nie
potrzebuje tej adnotacji.

## Kompilacja z ostrzeżeniami jako błędami (`-Werror`)

```
kotlinc -Werror PLIK.kt -d wynik.jar
```

Flaga podnosząca wszystkie ostrzeżenia kompilatora do poziomu błędu blokującego kompilację —
przydatne w bramce CI, gdzie zespół chce wymusić zerową tolerancję na ostrzeżenia (np. o
przestarzałych (`@Deprecated`) API), zamiast pozwalać im się cicho kumulować w dużym projekcie.

## detekt — statyczny analizator stylu Kotlin (uzupełnienie potwierdzonego braku ostrzeżeń kotlinc)

Przepis 8 głównego pliku potwierdził, że sam `kotlinc` nie ostrzega o nieużywanych zmiennych
lokalnych. Dedykowany linter **detekt** (jeśli dostępny w innym skillu/partii rejestru serwera)
wypełnia tę lukę — pełna analiza stylu, złożoności cyklomatycznej, potencjalnych błędów,
nieużywanego kodu — dokładnie ta kategoria kontroli, której `kotlinc` sam z siebie nie zapewnia
jako czysty kompilator.

## Uruchomienie testów bez frameworku (asercje ręczne, szybka weryfikacja)

```kotlin
fun main() {
    val wynik = 2 + 2
    check(wynik == 4) { "Oczekiwano 4, otrzymano $wynik" }
    println("Test przeszedl")
}
```

Wbudowana funkcja `check()` (biblioteka standardowa Kotlin) rzuca `IllegalStateException` z podanym
komunikatem, jeśli warunek jest fałszywy — prosty sposób na szybkie asercje w skrypcie/programie
testowym bez potrzeby pełnego frameworku testowego (JUnit itp.), który wymagałby dodatkowych
zależności spoza zakresu samego `kotlinc`.

## Porównanie czasu: kotlinc vs javac dla analogicznego zadania

Potwierdzone testem w głównym pliku: `kotlinc` na trywialnym pliku „hello world" — ok. 4,3 s.
Czysty `javac` (JDK, bez Kotlin) na analogicznie trywialnym pliku `.java` jest typowo **znacznie**
szybszy (ułamki sekundy, bez narzutu inicjalizacji dodatkowej warstwy kompilatora Kotlin na
kompilatorze Java pod spodem) — świadomy kompromis: bogatsza składnia i bezpieczeństwo null
(przepis 9) kosztem zauważalnie dłuższego czasu kompilacji, szczególnie odczuwalnego przy wielu
niezależnych, małych, pojedynczych wywołaniach `kotlinc` zamiast jednej, większej kompilacji
wsadowej (przepis 6 głównego pliku).

## Typowy błąd: pomylenie `val` (niemutowalne) z `var` (mutowalne)

```kotlin
val licznik = 0
licznik = licznik + 1  // error: val cannot be reassigned
```

Kompilator Kotlin **odmawia** kompilacji przy próbie przypisania do zmiennej zadeklarowanej `val`
(read-only, odpowiednik `final` w Javie) — częsty pierwszy błąd dla osób przechodzących z języków,
gdzie zwykłe zmienne są domyślnie mutowalne. Poprawka: `var licznik = 0` dla zmiennej, która
faktycznie ma się zmieniać, albo (lepiej stylistycznie w Kotlin) przebudowanie logiki, żeby
uniknąć mutacji w ogóle (np. przez `fold`/`sum` na kolekcji zamiast ręcznej pętli z akumulatorem).

## Podsumowanie wersji testowanego środowiska

Wszystkie przepisy tego skilla zweryfikowano na `kotlinc-jvm 2.4.20` działającym na `JRE
21.0.12.1+1-LTS` (ten sam JDK 21 co reszta narzędzi Java na tym serwerze, patrz rejestr programów
`java (jdk-21)`) — spójna, jedna wersja JVM dla całego ekosystemu Java/Kotlin na serwerze Nexusa,
bez potrzeby zarządzania osobnymi wersjami JRE dla różnych narzędzi tej samej platformy.
Warto to odnotować przy diagnozowaniu ewentualnych różnic zachowania między środowiskami
klienta a serwerem Nexusa.
