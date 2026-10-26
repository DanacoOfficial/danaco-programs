// skill: processing-java
// danaco-id: danaco-id-0594
// program: processing-java
// plik: assets/klatki.pde
// Wzór animacji programowej: 12 klatek PNG do złożenia w wideo (ffmpeg9 -i klatki/k-%04d.png).
int klatka = 0;

void setup() {
  size(320, 240);
}

void draw() {
  background(#12112a);
  fill(#e0662a);
  float x = map(sin(radians(klatka * 30)), -1, 1, 40, width - 40);
  ellipse(x, height / 2, 50, 50);
  saveFrame("klatki/k-####.png");
  klatka++;
  if (klatka >= 12) exit();
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `processing-java` · danaco-id-0594 · plik `assets/klatki.pde`
