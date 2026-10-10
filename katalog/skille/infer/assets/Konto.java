// skill: infer
// danaco-id: danaco-id-0732
// program: infer
// plik: assets/Konto.java
import java.util.HashMap;
import java.util.Map;
public class Konto {
  static Map<String, String> m = new HashMap<>();
  private int n;
  static int dl(String k) { return m.get(k).length(); }
  public synchronized void dodaj() { n++; }
  public void zeruj() { n = 0; }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `infer` · danaco-id-0732 · plik `assets/Konto.java`
