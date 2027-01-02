package main

import (
	"strings"

	"golang.org/x/mod/modfile"
	"golang.org/x/mod/module"
)

// Keep the go command's interpretation of indirect comments and replacements. A
// requirement is a minimum, so it must never enter SCALIBR's list of locked releases.
type requirement struct {
	module.Version
	Indirect bool // nothing in the module asks for it, neither an import nor a `tool` line
}

type manifest struct {
	Module  string
	Require []requirement
	Replace map[string]module.Version
	Use     []string
}

// Only the parsed directives cross the boundary. Syntax trees and errors may quote private comments.
func goManifest(name string, data []byte) *manifest {
	var out manifest
	var replacements []*modfile.Replace
	if name == "go.work" {
		f, err := modfile.ParseWork(name, data, nil)
		if err != nil {
			return nil
		}
		for _, use := range f.Use {
			out.Use = append(out.Use, use.Path)
		}
		replacements = f.Replace
	} else {
		f, err := modfile.Parse(name, data, nil)
		if err != nil {
			return nil
		}
		if f.Module != nil {
			out.Module = f.Module.Mod.Path
		}
		// A `tool` line makes a program a dependency of the module, whose requirement is `// indirect` as a rule
		// (https://go.dev/ref/mod#go-mod-file-tool). The longest path that holds the program's is its module.
		tools := make(map[string]bool, len(f.Tool))
		for _, t := range f.Tool {
			owner := ""
			for _, r := range f.Require {
				if len(r.Mod.Path) > len(owner) && strings.HasPrefix(t.Path+"/", r.Mod.Path+"/") {
					owner = r.Mod.Path
				}
			}
			tools[owner] = true
		}
		for _, r := range f.Require {
			out.Require = append(out.Require, requirement{r.Mod, r.Indirect && !tools[r.Mod.Path]})
		}
		replacements = f.Replace
	}
	out.Replace = make(map[string]module.Version, len(replacements))
	for _, r := range replacements {
		// Keep an unversioned replacement distinct from each version it can override.
		out.Replace[r.Old.Path+"@"+r.Old.Version] = r.New
	}
	return &out
}
