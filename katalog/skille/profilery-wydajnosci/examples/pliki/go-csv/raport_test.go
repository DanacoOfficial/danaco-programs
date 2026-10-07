package raport

import "testing"

func dane() [][]float64 {
	w := make([][]float64, 2000)
	for i := range w {
		w[i] = make([]float64, 8)
		for j := range w[i] {
			w[i][j] = float64(i*j) / 7
		}
	}
	return w
}

func BenchmarkCSV(b *testing.B) {
	d := dane()
	for i := 0; i < b.N; i++ {
		CSV(d)
	}
}
