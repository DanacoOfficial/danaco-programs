// skill: ghidra-headless
// danaco-id: danaco-id-0061
// program: ghidra-headless
// plik: scripts/ListaFunkcji.java
// Eksport listy funkcji (nazwa, adres, rozmiar w bajtach, liczba parametrów) do TSV; pierwszy argument skryptu to ścieżka wyniku.
//@category Nexus

import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import java.io.PrintWriter;

public class ListaFunkcji extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String sciezkaWyjscia = args.length > 0 ? args[0] : "funkcje.tsv";

        try (PrintWriter zapis = new PrintWriter(sciezkaWyjscia)) {
            zapis.println("nazwa\tadres\trozmiar_bajtow\tliczba_parametrow");
            FunctionIterator iter = currentProgram.getListing().getFunctions(true);
            int policzone = 0;
            while (iter.hasNext() && !monitor.isCancelled()) {
                Function funkcja = iter.next();
                long rozmiar = funkcja.getBody().getNumAddresses();
                zapis.println(funkcja.getName() + "\t" + funkcja.getEntryPoint() + "\t"
                        + rozmiar + "\t" + funkcja.getParameterCount());
                policzone++;
            }
            println("Zapisano " + policzone + " funkcji do " + sciezkaWyjscia);
        }
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `ghidra-headless` · danaco-id-0061 · plik `scripts/ListaFunkcji.java`
