// Command scalibr gives Stack Analyzer the lockfile readers of OSV-SCALIBR
// (https://github.com/google/osv-scalibr, Apache-2.0), compiled to WebAssembly. It sees only the text Stack Analyzer
// hands it: no file of the project, no network and no process.
package main

import (
	"bytes"
	"context"
	"io/fs"
	"testing/fstest"

	cpb "github.com/google/osv-scalibr/binary/proto/config_go_proto"
	"github.com/google/osv-scalibr/extractor"
	"github.com/google/osv-scalibr/extractor/filesystem"
	"github.com/google/osv-scalibr/extractor/filesystem/language/cpp/conanlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/dart/pubspec"
	"github.com/google/osv-scalibr/extractor/filesystem/language/dotnet/packagesconfig"
	"github.com/google/osv-scalibr/extractor/filesystem/language/dotnet/packageslockjson"
	"github.com/google/osv-scalibr/extractor/filesystem/language/dotnet/paketlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/elixir/mixlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/erlang/rebarlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/haskell/cabalprojectfreeze"
	"github.com/google/osv-scalibr/extractor/filesystem/language/haskell/stacklock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/java/gradlelockfile"
	"github.com/google/osv-scalibr/extractor/filesystem/language/javascript/bunlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/javascript/packagelockjson"
	"github.com/google/osv-scalibr/extractor/filesystem/language/javascript/pnpmlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/javascript/yarnlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/julia/manifesttoml"
	"github.com/google/osv-scalibr/extractor/filesystem/language/php/composerlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/python/pdmlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/python/pipfilelock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/python/poetrylock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/python/pylock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/python/uvlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/r/renvlock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/ruby/gemfilelock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/rust/cargolock"
	"github.com/google/osv-scalibr/extractor/filesystem/language/swift/packageresolved"
	"github.com/google/osv-scalibr/extractor/filesystem/language/swift/podfilelock"
	"github.com/google/osv-scalibr/extractor/filesystem/osv"
	"github.com/google/osv-scalibr/extractor/filesystem/simplefileapi"
)

// The readers of the files that record the exact version of every package. SCALIBR parses mix.lock twice, for Elixir
// and for Erlang, with the same code: one is enough.
var constructors = []func(*cpb.PluginConfig) (filesystem.Extractor, error){
	bunlock.New, packagelockjson.New, pnpmlock.New, yarnlock.New,
	pdmlock.New, pipfilelock.New, poetrylock.New, pylock.New, uvlock.New,
	cargolock.New, gemfilelock.New, composerlock.New, pubspec.New, mixlock.New, rebarlock.New,
	packageresolved.New, podfilelock.New, packagesconfig.New, packageslockjson.New, paketlock.New,
	gradlelockfile.New, cabalprojectfreeze.New, stacklock.New, renvlock.New, manifesttoml.New, conanlock.New,
}

// Package is a package a lockfile records, as SCALIBR states it.
type Package struct {
	Name    string   `json:"name"`
	Version string   `json:"version,omitempty"`
	Commit  string   `json:"commit,omitempty"` // a package taken from a Git repository, not from a registry
	Groups  []string `json:"groups,omitempty"` // none for a production package, and for a format that has no groups
	Line    int      `json:"line,omitempty"`
}

// Lockfile is what one file gave. Failed says that SCALIBR stopped at a part of it. Its message can quote the file, so
// it goes no further.
type Lockfile struct {
	Path     string    `json:"path"`
	Packages []Package `json:"packages"`
	Failed   bool      `json:"failed,omitempty"`
}

// Read gives the packages of each lockfile of a folder. SCALIBR looks beside some of them: npm-shrinkwrap.json comes
// before the package-lock.json of the same folder.
func Read(files map[string][]byte) ([]Lockfile, error) {
	folder := fstest.MapFS{}
	for path, data := range files {
		folder[path] = &fstest.MapFile{Data: data}
	}
	found := []Lockfile{}
	for _, construct := range constructors {
		reader, err := construct(&cpb.PluginConfig{})
		if err != nil {
			return nil, err
		}
		for path, data := range files {
			info, err := fs.Stat(folder, path)
			if err != nil {
				return nil, err
			}
			if reader.FileRequired(simplefileapi.New(path, info)) {
				found = append(found, extract(reader, folder, path, data, info))
			}
		}
	}
	return found, nil
}

func extract(reader filesystem.Extractor, folder fstest.MapFS, path string, data []byte, info fs.FileInfo) (lock Lockfile) {
	lock = Lockfile{Path: path, Packages: []Package{}}
	defer func() {
		if recover() != nil { // a reader that a hostile file breaks must not end the module, which reads the others
			lock.Failed = true
		}
	}()
	inventory, err := reader.Extract(context.Background(), &filesystem.ScanInput{
		FS: folder, Path: path, Info: info, Reader: bytes.NewReader(data),
	})
	lock.Failed = err != nil
	for _, pkg := range inventory.Packages {
		lock.Packages = append(lock.Packages, stated(pkg))
	}
	return lock
}

func stated(pkg *extractor.Package) Package {
	row := Package{Name: pkg.Name, Version: pkg.Version}
	if pkg.SourceCode != nil {
		row.Commit = pkg.SourceCode.Commit
	}
	if groups, ok := pkg.Metadata.(osv.DepGroups); ok {
		row.Groups = groups.DepGroups()
	}
	if at := pkg.Location.Descriptor; at != nil && at.File != nil {
		row.Line = at.File.LineNumber
	}
	return row
}
