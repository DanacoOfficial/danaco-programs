// skill: openrewrite · danaco-id: danaco-id-0809 · program: openrewrite · plik: assets/projekt-probny/src/main/java/pl/danaco/Zamowienia.java
package pl.danaco;

import java.util.ArrayList;
import java.util.List;

public class Zamowienia {
    private List<String> wpisy = new ArrayList<String>();

    public boolean pusta() {
        if (wpisy.size() == 0) {
            return true;
        } else {
            return false;
        }
    }

    public int dlugosc(String s) {
        Integer w = new Integer(s.length());
        if (s.equals(""))
            return 0;
        return w;
    }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
