// Command scalibr gives Mercury the lockfile readers of OSV-SCALIBR
// (https://github.com/google/osv-scalibr, Apache-2.0), compiled to WebAssembly. It sees only the name and the text of
// the lockfile Mercury hands it: no file of the project, no network and no process.
package main

import (
	"bytes"
	"cmp"
	"context"
	"encoding/json"
	"slices"
	"strings"
	"testing/fstest"
	"unsafe"

	"github.com/BurntSushi/toml"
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
	"github.com/google/osv-scalibr/log"
	"github.com/google/osv-scalibr/purl"
)

// The readers of the files that record the exact version of every package. SCALIBR reads mix.lock twice, for Elixir and
// for Erlang, with the same code: one is enough. Its reader of yarn.lock drops the address of each package, and Mercury
// reads that file with Yarn's own parser.
var constructors = []func(*cpb.PluginConfig) (filesystem.Extractor, error){
	bunlock.New, packagelockjson.New, pnpmlock.New,
	pdmlock.New, pipfilelock.New, poetrylock.New, pylock.New, uvlock.New,
	cargolock.New, gemfilelock.New, composerlock.New, pubspec.New, mixlock.New, rebarlock.New,
	packageresolved.New, podfilelock.New, packagesconfig.New, packageslockjson.New, paketlock.New,
	gradlelockfile.New, cabalprojectfreeze.New, stacklock.New, renvlock.New, manifesttoml.New, conanlock.New,
}

const (
	production = "prod" // the group of the packages that production needs
	// What Cargo writes for crates.io, also when it reads its sparse index or a mirror.
	cratesIO = "registry+https://github.com/rust-lang/crates.io-index"
)

// Lockfile is what one lockfile gave.
type Lockfile struct {
	Edges         [][2]int   `json:"edges,omitempty"`
	Roots         [][2]any   `json:"roots,omitempty"`
	Conditional   [][3]any   `json:"conditional,omitempty"` // uv source vertex or root group, destination, marker index
	Markers       []string   `json:"markers,omitempty"`
	ExtraComplete []bool     `json:"extraComplete,omitempty"` // uv extra vertices follow Packages, in graph order
	Partial       bool       `json:"partial,omitempty"`
	Type          string     `json:"type,omitempty"` // the type of its packages in a package URL
	Packages      [][]string `json:"packages"`       // the name, the version, then the groups the file gives the package
	// A package and the address or the path it comes from, in the lockfiles that beside reads. An address can hold a
	// credential: src/lockfiles.ts keeps its host alone.
	Sources [][2]string `json:"sources,omitempty"`
	Ignored int         `json:"ignored,omitempty"` // the entries left out of Packages
	Failed  bool        `json:"failed,omitempty"`  // SCALIBR stopped. Its message can quote the file, so it goes no further
}

// Read gives the packages of a lockfile. SCALIBR chooses the reader by the file's name.
func Read(name string, text []byte) (lock Lockfile) {
	lock = Lockfile{Packages: [][]string{}, Failed: true}
	defer func() {
		if recover() != nil { // a file that breaks its reader must not end the module, which reads the others
			lock.Failed = true
		}
	}()
	folder := fstest.MapFS{name: {Data: text}}
	info, err := folder.Stat(name)
	if err != nil {
		return lock
	}
	file := simplefileapi.New(name, info)
	for _, construct := range constructors {
		reader, err := construct(&cpb.PluginConfig{})
		if err != nil || !reader.FileRequired(file) {
			continue
		}
		found, err := reader.Extract(context.Background(), &filesystem.ScanInput{
			FS: folder, Path: name, Info: info, Reader: bytes.NewReader(text),
		})
		var said extra
		if err == nil {
			if said, err = beside(name, text); err != nil {
				return lock // without its origin, a private package would pass for the public one of the same name
			}
		}
		if len(said.sources) > 0 { // SCALIBR can have given none of their packages
			lock.Type = purl.TypePyPi
			if name == "Cargo.lock" {
				lock.Type = purl.TypeCargo
			}
		}
		for _, pkg := range found.Packages {
			switch {
			case said.own[release{pkg.Name, pkg.Version}], strings.HasPrefix(pkg.Version, "workspace:"): // Bun's own
			case !released(pkg):
				lock.Ignored++
			default:
				row := append([]string{pkg.Name, pkg.Version}, said.groups(name, pkg)...)
				lock.Type, lock.Packages = pkg.PURLType, append(lock.Packages, row)
			}
		}
		slices.SortFunc(lock.Packages, slices.Compare[[]string]) // some come in the order of a Go map
		lock.Packages = slices.CompactFunc(lock.Packages, slices.Equal[[]string])
		lock.Sources, lock.Failed = said.sources, err != nil
		if err == nil && (name == "Cargo.lock" || name == "uv.lock") {
			lock.graph(name, said)
		}
		return lock
	}
	return lock
}

// extra is what a lockfile says of its packages and SCALIBR does not pass on.
type extra struct {
	entries []entry
	members []string
	own     map[release]bool     // those of the project itself: their code is in it, and no registry has them
	needs   map[release][]string // the groups, in the files where SCALIBR drops some
	sources [][2]string          // a package and where it comes from
}

type release struct{ name, version string }

type place struct{ URL, Path string }

// entry is a package of Cargo.lock, pdm.lock, Pipfile.lock, poetry.lock, pylock.toml or uv.lock.
type entry struct {
	Dependencies   any
	Dev            map[string][]map[string]any `toml:"dev-dependencies"`
	Extras         map[string][]map[string]any `toml:"optional-dependencies"`
	Name, Version  string
	Groups         []string
	Category       string // the group, before Poetry 1.5
	Optional       bool
	Source         any    // an address in Cargo.lock, a table in poetry.lock and uv.lock
	Replace        string // in Cargo.lock, the package that Cargo builds in the place of this one
	Git, URL, File string
	Path, Index    string
	Directory, VCS place
	Archive, Sdist place
	Wheels, Files  []place
}

// own tells a package of the project itself.
func (pkg entry) own() bool {
	source, _ := pkg.Source.(map[string]any)
	return pkg.Directory.Path != "" || source["type"] == "directory" ||
		source["directory"] != nil || source["editable"] != nil || source["virtual"] != nil
}

// address gives where a package comes from, or nothing when the lockfile does not say it.
func (pkg entry) address() string {
	if source, _ := pkg.Source.(string); source == cratesIO {
		return "https://index.crates.io"
	} else if _, address, ok := strings.Cut(source, "+"); ok {
		return address
	}
	from := []string{pkg.Git, pkg.URL, pkg.File, pkg.Path, pkg.Directory.Path, pkg.VCS.URL, pkg.VCS.Path,
		pkg.Archive.URL, pkg.Archive.Path, pkg.Index}
	for _, file := range slices.Concat(pkg.Wheels, []place{pkg.Sdist}, pkg.Files) { // pip writes no index
		from = append(from, file.URL, file.Path)
	}
	return cmp.Or(from...)
}

// beside reads a lockfile again, with the parser that SCALIBR uses, where SCALIBR drops a part of what it says.
func beside(name string, text []byte) (said extra, err error) {
	var lock struct {
		Package, Packages []entry
		Manifest          struct{ Members []string }
	}
	switch name {
	case "Cargo.lock", "pdm.lock", "poetry.lock", "uv.lock":
		err = toml.Unmarshal(text, &lock)
	case "Pipfile.lock":
		lock.Packages, err = pipenv(text)
	default:
		if strings.HasPrefix(name, "pylock.") {
			err = toml.Unmarshal(text, &lock)
		}
	}
	said = extra{own: map[release]bool{}, needs: map[release][]string{}}
	// `[replace]` leaves the row of the package it takes out, beside that of the one Cargo builds, of the same name and
	// version (core/resolver/resolve.rs, Resolve::deps).
	said.entries = slices.DeleteFunc(slices.Concat(lock.Package, lock.Packages),
		func(pkg entry) bool { return pkg.Replace != "" })
	said.members = lock.Manifest.Members
	for _, pkg := range said.entries {
		at := release{pkg.Name, pkg.Version}
		folder := name == "Cargo.lock" && pkg.Source == nil // a crate of the workspace, or of another folder
		own, met := said.own[at]
		said.own[at] = (folder || pkg.own()) && (own || !met) // a registry can give the same release
		said.needs[at] = append(said.needs[at], pkg.needs(name)...)
		switch {
		case name == "poetry.lock", name == "uv.lock", !named(pkg.Name): // Daodan reads the sources of these two by itself
		case folder:
			said.sources = append(said.sources, [2]string{pkg.Name, "file:"})
		default:
			said.sources = append(said.sources, [2]string{pkg.Name, pkg.address()})
		}
	}
	slices.SortFunc(said.sources, func(a, b [2]string) int { return slices.Compare(a[:], b[:]) })
	said.sources = slices.Compact(said.sources)
	return said, err
}

// pipenv gives the packages of Pipfile.lock, by the category that asks for them. One that names no index comes from the
// first source.
func pipenv(text []byte) (found []entry, err error) {
	var lock struct {
		Meta struct {
			Sources []struct{ Name, URL string }
		} `json:"_meta"`
		Default, Develop map[string]entry
	}
	err = json.Unmarshal(text, &lock)
	indexes := map[string]string{}
	for _, source := range slices.Backward(lock.Meta.Sources) {
		indexes[source.Name], indexes[""] = source.URL, source.URL
	}
	for group, packages := range map[string]map[string]entry{"default": lock.Default, "develop": lock.Develop} {
		for name, pkg := range packages {
			pkg.Name, pkg.Version = name, strings.TrimPrefix(pkg.Version, "==")
			pkg.Groups, pkg.Index = []string{group}, indexes[pkg.Index]
			found = append(found, pkg)
		}
	}
	return found, err
}

// What the groups of a lockfile are called here. Poetry's others keep their names. PDM's others are left out: whether one
// is an extra or for development, only pyproject.toml says.
var words = map[string]map[string]string{
	"Pipfile.lock": {"default": production, "develop": "dev"},
	"pdm.lock":     {"default": production, "dev": "dev"},
	"poetry.lock":  {"main": production},
}

func (pkg entry) needs(name string) (found []string) {
	for _, group := range append(pkg.Groups, pkg.Category) {
		word := words[name][group]
		if word == production && pkg.Optional {
			word = "optional"
		} else if word == "" && name == "poetry.lock" {
			word = group
		}
		if word != "" {
			found = append(found, word)
		}
	}
	return found
}

// groups gives those that need a package, `prod` for production. None when the lockfile does not say it.
func (said extra) groups(name string, pkg *extractor.Package) []string {
	found := said.needs[release{pkg.Name, pkg.Version}]
	metadata, ok := pkg.Metadata.(osv.DepGroups)
	switch name {
	case "pdm.lock", "uv.lock":
		// SCALIBR takes PDM's other groups for extras, and the extras of the last package of uv.lock for the project's.
	case "composer.lock", "npm-shrinkwrap.json", "package-lock.json", "pnpm-lock.yaml":
		if ok {
			found = metadata.DepGroups()
		}
		if len(found) == 0 { // these files mark each package that production does not need
			found = []string{production}
		}
	default:
		if ok && len(found) == 0 {
			found = metadata.DepGroups()
		}
	}
	return slices.Compact(slices.Sorted(slices.Values(found)))
}

// released tells the packages to list from those to count: a package of a repository, of a folder or of an address, whose
// version or name can hold a credential.
func released(pkg *extractor.Package) bool {
	if !named(pkg.Name) || pkg.Version == "" || strings.ContainsAny(pkg.Version, ":/@") {
		return false
	}
	switch pkg.PURLType {
	case purl.TypeGit, purl.TypeGithub:
		return false
	case purl.TypeCargo, purl.TypePyPi: // listed with where it comes from, which decides what it is checked against
		return true
	case purl.TypeComposer, purl.TypeHex, purl.TypeJulia: // these lockfiles record a hash for a release too
		return true
	}
	return pkg.SourceCode == nil || pkg.SourceCode.Commit == ""
}

// named tells the name of a package from an address, which can hold a credential, and from a folder of a computer.
func named(name string) bool {
	return name != "" && name[0] != '/' && strings.LastIndex(name, "@") <= 0 &&
		!strings.Contains(name, "://") && !strings.ContainsAny(name, `?#\`)
}

// silent drops SCALIBR's messages, which quote the lines of a lockfile.
type silent struct{}

func (silent) Errorf(string, ...any) {}
func (silent) Error(...any)          {}
func (silent) Warnf(string, ...any)  {}
func (silent) Warn(...any)           {}
func (silent) Infof(string, ...any)  {}
func (silent) Info(...any)           {}
func (silent) Debugf(string, ...any) {}
func (silent) Debug(...any)          {}

func init() { log.SetLogger(silent{}) }

// The module is a library (`-buildmode=c-shared`): nothing calls main.
func main() {}

// The text the host writes and the answer it reads. Holding them here keeps the garbage collector away.
var question, reply []byte

//go:wasmexport ask
func ask(size uint32) unsafe.Pointer {
	question = make([]byte, size)
	return unsafe.Pointer(unsafe.SliceData(question))
}

// read answers the question, a file's name of the given size and then its text, with the JSON of its facts. It gives
// the size of the answer.
//
//go:wasmexport read
func read(name uint32) uint32 {
	file, data := string(question[:name]), question[name:]
	if file == "go.mod" || file == "go.work" {
		reply, _ = json.Marshal(goManifest(file, data))
	} else {
		reply, _ = json.Marshal(Read(file, data))
	}
	return uint32(len(reply))
}

//go:wasmexport answer
func answer() unsafe.Pointer { return unsafe.Pointer(unsafe.SliceData(reply)) }
