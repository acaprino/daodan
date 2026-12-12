package main

import (
	"maps"
	"testing"
)

func TestNamedUsesComposeInterpolation(t *testing.T) {
	values := map[string]string{"ESCAPED": "literal", "FALLBACK": "private", "TAG": "private"}
	used := map[string]string{}
	if named("$${ESCAPED}", values, used) {
		t.Fatal("an escaped dollar must stay literal")
	}
	if !named("${UNTRACKED:-${FALLBACK}}/$TAG", values, used) ||
		!maps.Equal(used, map[string]string{"FALLBACK": ".env", "TAG": ".env"}) {
		t.Fatalf("expected only tracked names, got %v", used)
	}
}
