// skill: dupl
// danaco-id: danaco-id-1270
// program: dupl
// plik: assets/klony.go

package a

func Suma(xs []int) int {
	suma := 0
	for _, x := range xs {
		if x > 0 {
			suma += x
		}
	}
	return suma
}

func Iloczyn(xs []int) int {
	iloczyn := 1
	for _, x := range xs {
		if x > 0 {
			iloczyn *= x
		}
	}
	return iloczyn
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `dupl` · danaco-id-1270 · plik `assets/klony.go`
