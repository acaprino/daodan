// Command scalibr gives Stack Analyzer the lockfile readers of OSV-SCALIBR
// (https://github.com/google/osv-scalibr, Apache-2.0), compiled to WebAssembly. It sees only the name and the text of
// the lockfile Stack Analyzer hands it: no file of the project, no network and no process.
package main

import (
	"bytes"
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
	"github.com/google/osv-scalibr/log"
	"github.com/google/osv-scalibr/purl"
)

// The readers of the files that record the exact version of every package. SCALIBR reads mix.lock twice, for Elixir and
// for Erlang, with the same code: one is enough.
var constructors = []func(*cpb.PluginConfig) (filesystem.Extractor, error){
	bunlock.New, packagelockjson.New, pnpmlock.New, yarnlock.New,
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
	Type     string     `json:"type,omitempty"`    // the type of its packages in a package URL
	Packages [][]string `json:"packages"`          // the name, the version, then the groups the file gives the package
	Ignored  int        `json:"ignored,omitempty"` // the entries that are no release of a registry
	Failed   bool       `json:"failed,omitempty"`  // SCALIBR stopped. Its message can quote the file, so it goes no further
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
		said := beside(name, text)
		for _, pkg := range found.Packages {
			if !released(pkg) || said.elsewhere[[2]string{pkg.Name, pkg.Version}] {
				lock.Ignored++
				continue
			}
			row := append([]string{pkg.Name, pkg.Version}, said.groups(name, pkg)...)
			lock.Type, lock.Packages = pkg.PURLType, append(lock.Packages, row)
		}
		slices.SortFunc(lock.Packages, slices.Compare[[]string]) // some come in the order of a Go map
		lock.Packages = slices.CompactFunc(lock.Packages, slices.Equal[[]string])
		lock.Failed = err != nil
		return lock
	}
	return lock
}

// extra is what a lockfile says of its packages and SCALIBR does not pass on.
type extra struct {
	marked    bool                   // each package that production does not need carries its group
	elsewhere map[[2]string]bool     // the packages of another registry, of a folder or of an address
	pdm       map[[2]string][]string // the groups of the packages of pdm.lock: SCALIBR drops `default` beside `dev`
}

func beside(name string, text []byte) (said extra) {
	switch name {
	case "composer.lock", "npm-shrinkwrap.json", "package-lock.json", "Pipfile.lock", "pnpm-lock.yaml":
		said.marked = true
	case "poetry.lock": // Poetry writes the groups since its version 2
		said.marked = bytes.Contains(text, []byte("\ngroups = ["))
	case "Cargo.lock", "pdm.lock":
		var lock struct {
			Packages []struct {
				Name, Version, Source, Path, URL string
				Groups                           []string
			} `toml:"package"`
		}
		_ = toml.Unmarshal(text, &lock) // SCALIBR's reader, with the same parser, reports a file that is not TOML
		said.elsewhere, said.pdm = map[[2]string]bool{}, map[[2]string][]string{}
		for _, pkg := range lock.Packages {
			key := [2]string{pkg.Name, pkg.Version}
			if pkg.Path != "" || pkg.URL != "" || pkg.Source != "" && pkg.Source != cratesIO {
				said.elsewhere[key] = true
			}
			for _, group := range pkg.Groups {
				switch group {
				case "default":
					said.pdm[key] = append(said.pdm[key], production)
				case "dev": // whether another group is an extra or for development, only pyproject.toml says
					said.pdm[key] = append(said.pdm[key], group)
				}
			}
		}
	}
	return said
}

// groups gives those that need a package, `prod` for production. None when the lockfile does not say it.
func (said extra) groups(name string, pkg *extractor.Package) []string {
	var found []string
	if name == "pdm.lock" {
		found = said.pdm[[2]string{pkg.Name, pkg.Version}]
	} else if metadata, ok := pkg.Metadata.(osv.DepGroups); ok && name != "uv.lock" {
		found = metadata.DepGroups() // in uv.lock SCALIBR takes the extras of the last package for the project's
	}
	if len(found) == 0 && said.marked {
		return []string{production}
	}
	return slices.Compact(slices.Sorted(slices.Values(found)))
}

// released tells a release of a registry. A package of a repository, of a folder or of an address is none, and the
// place of its version or of its name can hold a credential.
func released(pkg *extractor.Package) bool {
	if pkg.Name == "" || strings.Contains(pkg.Name, "://") || strings.LastIndex(pkg.Name, "@") > 0 {
		return false
	}
	switch {
	case pkg.Version == "" || strings.ContainsAny(pkg.Version, ":/@"):
		return false
	case pkg.Version == "0.0.0-use.local": // what Yarn writes for a package of the workspace
		return false
	}
	switch pkg.PURLType {
	case purl.TypeGit, purl.TypeGithub:
		return false
	case purl.TypeComposer, purl.TypeHex, purl.TypeJulia: // these lockfiles record a hash for a release too
		return true
	}
	return pkg.SourceCode == nil || pkg.SourceCode.Commit == ""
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

// read answers the question, a file's name of the given size and then its text, with the JSON of a Lockfile. It gives
// the size of the answer.
//
//go:wasmexport read
func read(name uint32) uint32 {
	reply, _ = json.Marshal(Read(string(question[:name]), question[name:]))
	return uint32(len(reply))
}

//go:wasmexport answer
func answer() unsafe.Pointer { return unsafe.Pointer(unsafe.SliceData(reply)) }
