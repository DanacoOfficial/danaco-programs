// skill: processing-java
// danaco-id: danaco-id-0594
// program: processing-java
// plik: assets/plakat.pde
// Wzór plakatu generatywnego: PNG i wektorowy PDF z tego samego ziarna; ziarno z args[0] (domyślnie 42).
import processing.pdf.*;

void rysuj(PGraphics g, int ziarno) {
  randomSeed(ziarno);
  g.background(#12112a);
  g.noStroke();
  for (int i = 0; i < 40; i++) {
    g.fill(i % 2 == 0 ? color(#e0662a, 200) : color(#6d5ce8, 200));
    g.ellipse(random(g.width), random(g.height), random(30, 120), random(30, 120));
  }
}

void setup() {
  size(800, 600);
  int ziarno = (args != null && args.length > 0) ? int(args[0]) : 42;
  rysuj(g, ziarno);
  save("plakat-" + ziarno + ".png");
  PGraphics pdf = createGraphics(800, 600, PDF, "plakat-" + ziarno + ".pdf");
  pdf.beginDraw();
  rysuj(pdf, ziarno);
  pdf.dispose();
  pdf.endDraw();
  println("ziarno " + ziarno + ": plakat-" + ziarno + ".png, plakat-" + ziarno + ".pdf");
  exit();
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `processing-java` · danaco-id-0594 · plik `assets/plakat.pde`
