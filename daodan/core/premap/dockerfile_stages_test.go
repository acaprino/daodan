package main

import (
	"maps"
	"os"
	"path/filepath"
	"slices"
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

func TestReadNamesTheArgumentsABaseLacks(t *testing.T) {
	path := filepath.Join(t.TempDir(), "Dockerfile")
	text := "ARG REGISTRY\nARG TAG=1\nFROM ${REGISTRY}/app:${TAG}\nFROM build-${TARGETARCH}\nFROM app:${TAG}\n" +
		"FROM ${REGISTRY:-docker.io}/library/node:22\nEXPOSE ${PORT:-80} 443\n"
	if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	stages, err := read(path, map[string]string{})
	if err != nil {
		t.Fatal(err)
	}
	if len(stages) != 4 || !slices.Equal(stages[0].Unmatched, []string{"REGISTRY"}) ||
		!slices.Equal(stages[1].Unmatched, []string{"TARGETARCH"}) || stages[2].Unmatched != nil ||
		stages[2].Base != "app:1" || stages[3].Unmatched != nil || stages[3].Base != "docker.io/library/node:22" ||
		!slices.Equal(stages[3].Commands[0].Ports, []string{"80", "443"}) { // a shell default fills the base and the port
		t.Fatalf("unexpected stages: %+v", stages)
	}
}
