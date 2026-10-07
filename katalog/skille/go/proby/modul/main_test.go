package main

import "testing"

func TestPowitanie(t *testing.T) {
	got := Powitanie("Świat")
	want := "Witaj, Świat! Łączymy się z serwerem Danaco."
	if got != want {
		t.Errorf("Powitanie() = %q, chciano %q", got, want)
	}
}
