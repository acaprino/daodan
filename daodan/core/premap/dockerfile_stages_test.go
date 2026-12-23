package main

import (
	"encoding/json"
	"maps"
	"os"
	"os/exec"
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

func TestBaseDefaultsSurviveAMissingArgument(t *testing.T) {
	path := filepath.Join(t.TempDir(), "Dockerfile")
	for _, tc := range []struct {
		word, base string
		missing    []string
	}{
		{"${REGISTRY:-docker.io}/library/node:${V}", "docker.io/library/node:", []string{"V"}},
		{"${PREFIX:-}node:${V}", "node:", []string{"V"}},
		{"${PREFIX-}node:$TAG", "node:", []string{"TAG"}},
		{"${V:-}node:$V", "node:", []string{"V"}},
		{"${HOST:-${PREFIX:-}}node:$V", "node:", []string{"V"}},
		{"${HOST:-${PREFIX}}node:$V", "", []string{"PREFIX", "V"}},
		{"node:${TAG:-}", "node:", []string{"TAG"}},
		{"${IMAGE:-}", "", []string{"IMAGE"}},
		{"${PREFIX:-}node:${TAG:-}", "", []string{"PREFIX", "TAG"}},
		{"${REGISTRY-registry.example}/api:$TAG", "registry.example/api:", []string{"TAG"}},
		{"${HOST:-${ALT:-registry.example}}/api:$TAG", "registry.example/api:", []string{"TAG"}},
		{"${V:-registry.example}/api:$V", "registry.example/api:", []string{"V"}},
		{"${HOST:-registry.example}/$IMAGE:$TAG", "", []string{"IMAGE", "TAG"}},
		{"${HOST}/api:${TAG:-latest}", "", []string{"HOST"}},
		{"node:${V:?required}", "", []string{"V"}},
	} {
		if err := os.WriteFile(path, []byte("FROM "+tc.word+"\n"), 0o644); err != nil {
			t.Fatal(err)
		}
		stages, err := read(path, nil)
		if err != nil || len(stages) != 1 || stages[0].Base != tc.base || !slices.Equal(stages[0].Unmatched, tc.missing) {
			t.Errorf("FROM %s: stages %+v, error %v", tc.word, stages, err)
		}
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

func TestIgnoredWalksAContextOnceForEveryServiceThatBuildsIt(t *testing.T) {
	dir := t.TempDir()
	for name, text := range map[string]string{".dockerignore": "*.log\n", "a.log": "", "Dockerfile": "FROM alpine\n"} {
		if err := os.WriteFile(filepath.Join(dir, name), []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	file, first, err := ignored(dir, filepath.Join(dir, "Dockerfile"))
	if err != nil || file != filepath.Join(dir, ".dockerignore") || !slices.Equal(first, []string{"a.log"}) {
		t.Fatalf("unexpected exclusions: %q %v %v", file, first, err)
	}
	// the context does not change during the run: a second service building it reads the first walk
	if err := os.WriteFile(filepath.Join(dir, "b.log"), nil, 0o644); err != nil {
		t.Fatal(err)
	}
	if _, again, err := ignored(dir, filepath.Join(dir, "Dockerfile")); err != nil || !slices.Equal(again, first) {
		t.Fatalf("expected the first walk again, got %v %v", again, err)
	}
}

func TestComposeBuildArgsPreserveBareEmptyAndAssignedValues(t *testing.T) {
	for _, data := range []string{
		`["BARE","EMPTY=","KEY=first","KEY=a=b"]`,
		`{"BARE":null,"EMPTY":"","KEY":"a=b"}`,
	} {
		var args composeArgs
		if err := json.Unmarshal([]byte(data), &args); err != nil {
			t.Fatal(err)
		}
		if bare, ok := args["BARE"]; !ok || bare != nil || len(args) != 3 ||
			args["EMPTY"] == nil || *args["EMPTY"] != "" || args["KEY"] == nil || *args["KEY"] != "a=b" {
			t.Fatalf("unexpected build arguments for %s", data)
		}
	}
	for _, data := range []string{`"KEY=no"`, `["KEY=yes",42]`, `{"KEY":[]}`} {
		var args composeArgs
		if json.Unmarshal([]byte(data), &args) == nil {
			t.Fatalf("accepted malformed build arguments: %s", data)
		}
	}
}

func TestComposeModelHoldsTheBuildsOfEveryProfile(t *testing.T) {
	if _, err := exec.LookPath("docker-compose"); err != nil {
		t.Skip("docker-compose is not installed")
	}
	dir := t.TempDir()
	text := "services:\n  web:\n    build: .\n  e2e:\n    build: .\n    profiles: [test]\n"
	if err := os.WriteFile(filepath.Join(dir, "compose.yaml"), []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	t.Chdir(dir)
	real, _, _, err := models([]string{"compose.yaml"}, dir)
	if err != nil {
		t.Fatal(err)
	}
	web, e2e := real.Services["web"], real.Services["e2e"]
	if web.Build == nil || len(web.Profiles) != 0 || e2e.Build == nil || !slices.Equal(e2e.Profiles, []string{"test"}) {
		t.Fatalf("expected the profile's build beside the default one: %+v", real.Services)
	}
}

func TestComposeModelReadsTheBuildsPastAProfileServicesMissingEnvFile(t *testing.T) {
	if _, err := exec.LookPath("docker-compose"); err != nil {
		t.Skip("docker-compose is not installed")
	}
	dir := t.TempDir()
	text := "services:\n  app:\n    build: .\n  e2e:\n    build: .\n    profiles: [test]\n    env_file: e2e.env\n"
	if err := os.WriteFile(filepath.Join(dir, "compose.yaml"), []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	t.Chdir(dir)
	real, raw, _, err := models([]string{"compose.yaml"}, dir)
	if err != nil {
		t.Fatalf("e2e.env is not in the project, and no build reads it: %v", err)
	}
	for _, model := range []composed{real, raw} {
		if model.Services["app"].Build == nil || model.Services["e2e"].Build == nil {
			t.Fatalf("expected both builds: %+v", model.Services)
		}
	}
}
