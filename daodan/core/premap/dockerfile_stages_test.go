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
	text := "ARG REGISTRY\nARG TAG=1\nARG NODE_VERSION\nFROM ${REGISTRY}/app:${TAG}\nFROM build-${TARGETARCH}\n" +
		"FROM app:${TAG}\nFROM ${REGISTRY:-docker.io}/library/node:22\nEXPOSE ${PORT:-80} 443\n" +
		"FROM node:${NODE_VERSION}\nFROM alpine AS build-\nFROM build-${TARGETARCH}\n"
	if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	stages, err := read(path, map[string]string{})
	if err != nil {
		t.Fatal(err)
	}
	if len(stages) != 7 || !slices.Equal(stages[0].Unmatched, []string{"REGISTRY"}) || stages[0].Base != "" ||
		!slices.Equal(stages[1].Unmatched, []string{"TARGETARCH"}) || stages[1].Base != "" ||
		stages[2].Unmatched != nil || stages[2].Base != "app:1" || stages[3].Unmatched != nil ||
		stages[3].Base != "docker.io/library/node:22" ||
		!slices.Equal(stages[3].Commands[0].Ports, []string{"80", "443"}) { // a shell default fills the base and the port
		t.Fatalf("unexpected stages: %+v", stages)
	}
	// the tag alone lacks a value: the repository stays; an earlier stage of the name left is the base
	if !slices.Equal(stages[4].Unmatched, []string{"NODE_VERSION"}) || stages[4].Base != "node:" ||
		!slices.Equal(stages[6].Unmatched, []string{"TARGETARCH"}) || stages[6].Base != "build-" ||
		stages[6].BaseStage == nil || *stages[6].BaseStage != 5 {
		t.Fatalf("unexpected stages: %+v", stages[4:])
	}
}
