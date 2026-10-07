package raport

import (
	"strconv"
	"strings"
)

// CSV buduje raport CSV z wierszy. Wersja 2: jeden bufor (strings.Builder) z prealokacją,
// liczby dopisywane bez pośrednich napisów (strconv.AppendFloat).
func CSV(wiersze [][]float64) string {
	var b strings.Builder
	b.Grow(len(wiersze) * len(wiersze[0]) * 10)
	buf := make([]byte, 0, 32)
	for _, w := range wiersze {
		for j, v := range w {
			if j > 0 {
				b.WriteByte(';')
			}
			buf = strconv.AppendFloat(buf[:0], v, 'f', 2, 64)
			b.Write(buf)
		}
		b.WriteByte('\n')
	}
	return b.String()
}
