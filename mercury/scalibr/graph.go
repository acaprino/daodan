package main

import (
	"slices"
	"strings"
)

// SCALIBR exports releases, not the edges. Reuse beside's decoded TOML. Cargo's lockfile
// encode.rs writes a name, optionally its version and source. uv's lock/mod.rs writes a
// dependency table, qualifying a fork by version and source. Never join ambiguous rows.
func (lock *Lockfile) graph(file string, said extra) {
	positions := make(map[release]int)
	for i, row := range lock.Packages {
		positions[release{row[0], row[1]}] = i
	}
	// A release collapsed by the reader cannot identify which of two sources owns an edge.
	counts := make(map[release]int)
	names := make(map[string]int)
	index := func(pkg entry) int {
		id := release{pkg.Name, pkg.Version}
		if pos, ok := positions[id]; ok && counts[id] == 1 {
			return pos
		}
		return -1
	}
	for _, pkg := range said.entries {
		counts[release{pkg.Name, pkg.Version}]++
		names[pkg.Name]++
	}
	byName := make(map[string]int)
	for _, pkg := range said.entries {
		if names[pkg.Name] == 1 {
			byName[pkg.Name] = index(pkg)
		}
	}
	connect := func(from int, group, name, version string) {
		to, ok := byName[name]
		if version != "" {
			to, ok = positions[release{name, version}]
			ok = ok && counts[release{name, version}] == 1
		}
		if !ok || to < 0 {
			lock.Partial = true
		} else if group != "" {
			lock.Roots = append(lock.Roots, [2]any{to, group})
		} else if from >= 0 {
			lock.Edges = append(lock.Edges, [2]int{from, to})
		}
	}
	for _, pkg := range said.entries {
		from := index(pkg)
		group := ""
		if file == "Cargo.lock" && pkg.Source == nil {
			if names[pkg.Name] != 1 || !named(pkg.Name) {
				lock.Partial = true
				continue
			}
			group = "cargo:" + pkg.Name
		} else if file == "uv.lock" && pkg.own() {
			src, _ := pkg.Source.(map[string]any)
			if src["editable"] != "." && src["virtual"] != "." && !slices.Contains(said.members, pkg.Name) {
				continue
			}
			group = production
			for _, deps := range pkg.Dev {
				for _, dep := range deps {
					name, _ := dep["name"].(string)
					version, _ := dep["version"].(string)
					connect(from, "dev", name, version)
				}
			}
		} else if from < 0 {
			lock.Partial = true
			continue
		}
		deps, ok := pkg.Dependencies.([]any)
		if !ok && pkg.Dependencies != nil {
			lock.Partial = true
		}
		for _, dep := range deps {
			var name, version string
			if file == "Cargo.lock" {
				value, _ := dep.(string)
				name, version, _ = strings.Cut(value, " ")
				version, _, _ = strings.Cut(version, " ")
			} else {
				ref, _ := dep.(map[string]any)
				name, _ = ref["name"].(string)
				version, _ = ref["version"].(string)
			}
			connect(from, group, name, version)
		}
	}
	slices.SortFunc(lock.Roots, func(a, b [2]any) int {
		if a[0] == b[0] {
			return strings.Compare(a[1].(string), b[1].(string))
		}
		return a[0].(int) - b[0].(int)
	})
}
