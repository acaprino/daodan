package main

import (
	"maps"
	"reflect"
	"slices"
	"strings"
	"unicode"
)

// SCALIBR exports releases, not the edges. Reuse beside's decoded TOML. Cargo's lockfile
// encode.rs writes a name, optionally its version and source. uv's lock/mod.rs writes a
// dependency table, qualifying a fork by version and source. Never join ambiguous rows.
func (lock *Lockfile) graph(file string, said extra) {
	if file == "uv.lock" && len(lock.Packages) == 0 {
		return // a workspace of local packages alone has no external release to classify
	}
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
	// Local members are roots in their own right. An edge between two members is
	// neither a missing registry package nor evidence of an external release.
	members := make(map[string]bool)
	for _, name := range said.members {
		members[name] = true
	}
	local := make(map[release]bool)
	byName := make(map[string]release)
	// uv-lock/src/lock/mod.rs (PackageWire, DependencyWire) gives each extra its own
	// dependencies. A request selects the base and only its named extras. SCALIBR
	// gives no such edges. Use opaque indices so an extra never becomes a package.
	type option struct {
		id   release
		name string
	}
	extras := make(map[option]int)
	sources := make(map[release]any)
	for _, pkg := range said.entries {
		id := release{pkg.Name, pkg.Version}
		if names[pkg.Name] == 1 {
			byName[pkg.Name] = id
		}
		if file == "Cargo.lock" && pkg.Source == nil {
			local[id] = true
		} else if file == "uv.lock" && pkg.own() {
			src, _ := pkg.Source.(map[string]any)
			local[id] = src["editable"] == "." || src["virtual"] == "." || members[pkg.Name]
		}
		if file == "uv.lock" && counts[id] == 1 {
			sources[id] = pkg.Source
			for _, name := range slices.Sorted(maps.Keys(pkg.Extras)) {
				extras[option{id, name}] = len(lock.Packages) + len(lock.ExtraComplete)
				lock.ExtraComplete = append(lock.ExtraComplete, true)
			}
		}
	}
	missing := func(from int) {
		if from >= len(lock.Packages) {
			// A broken optional branch matters only if a root reaches it.
			lock.ExtraComplete[from-len(lock.Packages)] = false
		} else {
			lock.Partial = true
		}
	}
	// Intern the marker once, even for requests that also select many extras.
	// Python's packaging evaluates it only for a known interpreter. An invalid
	// marker or an address stays conditional without carrying its text.
	markers := make(map[string]int)
	marker := func(raw any) int {
		text, _ := raw.(string)
		if len(text) > 1024 || !named(text) || strings.ContainsAny(text, ":/@") ||
			strings.IndexFunc(text, func(r rune) bool { return !unicode.IsPrint(r) }) >= 0 {
			text = ""
		}
		if pos, ok := markers[text]; ok {
			return pos
		}
		pos := len(lock.Markers)
		markers[text] = pos
		lock.Markers = append(lock.Markers, text)
		return pos
	}
	connect := func(from int, group, name, version string, ref map[string]any) {
		id := byName[name]
		if version != "" {
			id = release{name, version}
		}
		to, ok := positions[id]
		if counts[id] != 1 || (!ok && !local[id]) || (ref["source"] != nil && !reflect.DeepEqual(ref["source"], sources[id])) {
			missing(from)
			return
		}
		condition := -1
		if raw := ref["marker"]; raw != nil {
			condition = marker(raw)
		}
		link := func(target int) {
			if condition >= 0 {
				var source any = from
				if group != "" {
					source = group
				}
				lock.Conditional = append(lock.Conditional, [3]any{source, target, condition})
			} else if group != "" {
				lock.Roots = append(lock.Roots, [2]any{target, group})
			} else {
				lock.Edges = append(lock.Edges, [2]int{from, target})
			}
		}
		if !local[id] {
			link(to)
		}
		requested, valid := ref["extra"].([]any)
		if !valid && ref["extra"] != nil {
			missing(from)
		}
		for _, raw := range requested {
			if extra, ok := raw.(string); !ok || extra == "" {
				missing(from)
			} else if vertex, exists := extras[option{id, extra}]; exists {
				link(vertex)
			}
		}
	}
	uv := func(from int, group string, ref map[string]any) {
		name, _ := ref["name"].(string)
		version, valid := ref["version"].(string)
		if name == "" || (ref["version"] != nil && (!valid || version == "")) {
			missing(from)
			return
		}
		connect(from, group, name, version, ref)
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
			if !local[release{pkg.Name, pkg.Version}] {
				continue
			}
			group = production
			for _, key := range slices.Sorted(maps.Keys(pkg.Dev)) {
				for _, dep := range pkg.Dev[key] {
					uv(from, "dev", dep)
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
			if file == "Cargo.lock" {
				value, _ := dep.(string)
				name, version, _ := strings.Cut(value, " ")
				version, _, _ = strings.Cut(version, " ")
				connect(from, group, name, version, nil)
			} else {
				ref, _ := dep.(map[string]any)
				uv(from, group, ref)
			}
		}
		if file == "uv.lock" {
			for _, key := range slices.Sorted(maps.Keys(pkg.Extras)) {
				if vertex, ok := extras[option{release{pkg.Name, pkg.Version}, key}]; ok {
					for _, dep := range pkg.Extras[key] {
						uv(vertex, "", dep)
					}
				}
			}
		}
	}
	slices.SortFunc(lock.Roots, func(a, b [2]any) int {
		if a[0] == b[0] {
			return strings.Compare(a[1].(string), b[1].(string))
		}
		return a[0].(int) - b[0].(int)
	})
}
