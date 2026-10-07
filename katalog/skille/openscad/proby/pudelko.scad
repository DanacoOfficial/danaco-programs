// Prosty model testowy: pudełko z zaokrąglonymi krawędziami i otworem na logo
szerokosc = 40;
glebokosc = 25;
wysokosc = 15;
promien = 3;
$fn = 48; // gładkość krzywych - wyższe = gładsze, wolniejsze

module pudelko_zaokraglone(w, g, h, r) {
    hull() {
        for (x = [r, w - r])
            for (y = [r, g - r])
                translate([x, y, 0])
                    cylinder(h = h, r = r);
    }
}

difference() {
    pudelko_zaokraglone(szerokosc, glebokosc, wysokosc, promien);
    translate([szerokosc/2, glebokosc/2, wysokosc - 2])
        cylinder(h = 3, r = 8, $fn = 64);
}
