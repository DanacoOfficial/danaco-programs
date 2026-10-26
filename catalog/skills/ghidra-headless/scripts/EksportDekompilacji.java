// skill: ghidra-headless
// danaco-id: danaco-id-0061
// program: ghidra-headless
// plik: scripts/EksportDekompilacji.java
// Eksport dekompilacji (pseudo-C) wszystkich funkcji do jednego pliku tekstowego; pierwszy argument skryptu to ścieżka wyniku.
//@category Nexus

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import java.io.PrintWriter;

public class EksportDekompilacji extends GhidraScript {

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String sciezkaWyjscia = args.length > 0 ? args[0] : "dekompilacja.txt";

        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);

        int policzone = 0;
        try (PrintWriter zapis = new PrintWriter(sciezkaWyjscia)) {
            FunctionIterator iter = currentProgram.getListing().getFunctions(true);
            while (iter.hasNext() && !monitor.isCancelled()) {
                Function funkcja = iter.next();
                zapis.println("// === " + funkcja.getName() + " @ " + funkcja.getEntryPoint() + " ===");
                DecompileResults wynik = decompiler.decompileFunction(funkcja, 30, monitor);
                if (wynik != null && wynik.decompileCompleted()) {
                    zapis.println(wynik.getDecompiledFunction().getC());
                } else {
                    zapis.println("// dekompilacja nieudana lub przekroczony czas");
                }
                zapis.println();
                policzone++;
            }
        }
        decompiler.dispose();
        println("Zapisano dekompilacje " + policzone + " funkcji do " + sciezkaWyjscia);
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `ghidra-headless` · danaco-id-0061 · plik `scripts/EksportDekompilacji.java`
