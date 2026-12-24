// Prints the stages of the Dockerfile given, with the build arguments given as a JSON object, or of each build
// a Compose model declares (`--compose`, Compose's own `config --format json`), as BuildKit's own Dockerfile
// frontend reads them: each stage's name and base, the base expanded with the arguments declared
// before the first FROM; each instruction with its lines, its words expanded as BuildKit expands them with the
// stage's ARG and ENV values, the names it references that no ARG or ENV gives (`unmatched`: the base image's
// environment may), and its flags; and what the build's .dockerignore leaves out of its context, by BuildKit's
// own matcher. With `--cli`, a `docker` command a CI step runs, as Buildx's own `build` command reads it. Daodan
// builds it with BuildKit and Buildx at the versions `premap/dockerfile.py` pins; it reads the files and runs nothing.
package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strings"

	"github.com/compose-spec/compose-go/v2/template"
	"github.com/compose-spec/compose-go/v2/types"
	"github.com/distribution/reference"
	"github.com/docker/buildx/commands"
	dockercli "github.com/docker/cli/cli/command"
	"github.com/moby/buildkit/frontend/dockerfile/instructions"
	"github.com/moby/buildkit/frontend/dockerfile/linter"
	"github.com/moby/buildkit/frontend/dockerfile/parser"
	"github.com/moby/buildkit/frontend/dockerfile/shell"
	"github.com/moby/patternmatcher"
	"github.com/moby/patternmatcher/ignorefile"
)

// The variables an instruction expands with, in the order they were set.
type variables struct {
	keys   []string
	values map[string]string
}

func (v *variables) Get(key string) (string, bool) { value, ok := v.values[key]; return value, ok }
func (v *variables) Keys() []string                 { return v.keys }

func (v *variables) set(key, value string) {
	if _, ok := v.values[key]; !ok {
		v.keys = append(v.keys, key)
	}
	v.values[key] = value
}

func (v *variables) clone() *variables {
	out := &variables{values: map[string]string{}}
	for _, key := range v.keys {
		out.set(key, v.values[key])
	}
	return out
}

type mount struct {
	Type     string `json:"type"`
	Target   string `json:"target"`
	Source   string `json:"source,omitempty"`
	From     string `json:"from,omitempty"`
	ID       string `json:"id,omitempty"`
	Required bool   `json:"required,omitempty"`
}

type file struct {
	Name string `json:"name"`
	Data string `json:"data"`
}

type command struct {
	Kind      string            `json:"kind"`
	Line      int               `json:"line"`
	EndLine   int               `json:"end_line"`
	Original  string            `json:"original"`
	Unmatched []string          `json:"unmatched,omitempty"`
	Cmd       []string          `json:"cmd,omitempty"`
	Shell     *bool             `json:"shell,omitempty"`
	Files     []file            `json:"files,omitempty"`
	Mounts    []mount           `json:"mounts,omitempty"`
	Network   string            `json:"network,omitempty"`
	Security  string            `json:"security,omitempty"`
	Sources   []string          `json:"sources,omitempty"`
	Dest      string            `json:"dest,omitempty"`
	From      string            `json:"from,omitempty"`
	Chown     string            `json:"chown,omitempty"`
	Chmod     string            `json:"chmod,omitempty"`
	Flags     []string          `json:"flags,omitempty"`
	Env       [][2]string       `json:"env,omitempty"`
	Args      []map[string]*string `json:"args,omitempty"`
	Path      string            `json:"path,omitempty"`
	User      string            `json:"user,omitempty"`
	ShellForm []string          `json:"shell_form,omitempty"`
	Ports     []string          `json:"ports,omitempty"`
}

type stage struct {
	Name      string    `json:"name"`
	Base      string    `json:"base"`
	BaseStage *int      `json:"base_stage"`
	Line      int       `json:"line"`
	Platform  string    `json:"platform,omitempty"`
	// The arguments BuildKit has no value for in a base name that is then no image reference: a platform argument, an
	// ARG without a default. Base is then empty where the repository depends on them (`oneRepository`); it stays where
	// an earlier stage has what is left as its name, or where the tag alone lacks its value (`node:`).
	Unmatched []string  `json:"unmatched,omitempty"`
	Commands  []command `json:"commands"`
}

func lines(location []parser.Range) (int, int) {
	if len(location) == 0 {
		return 0, 0
	}
	return location[0].Start.Line, location[len(location)-1].End.Line
}

// Compose may keep list syntax with --no-interpolate. Use its own semantics for
// KEY, KEY= and KEY=value, so raw references stay paired with the resolved values.
type composeArgs types.MappingWithEquals

func (args *composeArgs) UnmarshalJSON(data []byte) error {
	if data[0] != '[' {
		return json.Unmarshal(data, (*types.MappingWithEquals)(args))
	}
	var list []string
	if err := json.Unmarshal(data, &list); err != nil {
		return err
	}
	*args = composeArgs(types.NewMappingWithEquals(list))
	return nil
}

// A build Compose declares: what `docker-compose config --format json` gives of a service's `build`, and the profiles
// that start the service (none: Compose starts it by default).
type composed struct {
	Services map[string]struct {
		Profiles []string `json:"profiles"`
		Build    *struct {
			Context    string      `json:"context"`
			Dockerfile string      `json:"dockerfile"`
			Args       composeArgs `json:"args"`
			Target     string      `json:"target"`
		} `json:"build"`
	} `json:"services"`
}

func fail(err error) {
	fmt.Fprintln(os.Stderr, err)
	os.Exit(1)
}

// The values of the tracked .env files, which the pre-map's container keeps beside the copy (Daodan's
// container.dotenv_copy, {file: {name: value}}, files relative to the copy) while the files themselves hold placeholders.
const dotenvValues = "/daodan/state/dotenv-values.json"

// Compose's `-f` words for `files`: each, in order; a single file under one of its default names also has the
// default override beside it, which Compose merges by itself when no file is named (`_overrides` in
// premap/compose.py). Several files are a secondary file layered over its primary (`_layer` there).
func fileArgs(files []string) []string {
	args := []string{}
	for _, file := range files {
		args = append(args, "-f", file)
	}
	for _, name := range []string{"compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml"} {
		if len(files) != 1 || name != files[0] {
			continue
		}
		for _, override := range []string{"compose.override.yml", "compose.override.yaml",
			"docker-compose.override.yml", "docker-compose.override.yaml"} {
			if info, err := os.Stat(override); err == nil && !info.IsDir() {
				return append(args, "-f", override)
			}
		}
	}
	return args
}

// Compose's model of `file`, in its folder, with every profile's services (compose-go's profile `*`) and no service's
// env_file read (`--no-env-resolution`: a build reads none, and a profile's missing one would fail the whole file):
// once with the values of its folder's tracked .env in the environment, which Compose prefers to the file's
// placeholders (the model the build reads), once with nothing interpolated (what names a variable). An error is
// Compose's own words of the run without the values, which hold none.
func models(files []string, root string) (real, raw composed, values map[string]string, err error) {
	known := map[string]map[string]string{}
	if data, readErr := os.ReadFile(dotenvValues); readErr == nil {
		_ = json.Unmarshal(data, &known)
	}
	here, _ := os.Getwd()
	env, _ := filepath.Rel(root, filepath.Join(here, ".env"))
	values = known[filepath.ToSlash(env)]
	run := func(into *composed, extra []string, more ...string) error {
		command := exec.Command("docker-compose", append(append(fileArgs(files), "--profile", "*", "config", "--format",
			"json", "--no-env-resolution"), more...)...)
		command.Env = append(os.Environ(), extra...)
		out, err := command.Output()
		if err == nil {
			err = json.Unmarshal(out, into)
		}
		return err
	}
	given := []string{}
	for name, value := range values {
		given = append(given, name+"="+value)
	}
	if err = run(&real, given); err != nil {
		command := exec.Command("docker-compose", append(fileArgs(files), "--profile", "*", "config", "--format", "json",
			"--no-env-resolution")...)
		if _, plain := command.Output(); plain != nil {
			if exit, ok := plain.(*exec.ExitError); ok {
				return real, raw, values, errors.New(strings.TrimSpace(string(exit.Stderr)))
			}
			return real, raw, values, plain
		}
		return real, raw, values, errors.New("docker compose config did not read the files with the tracked .env")
	}
	err = run(&raw, nil, "--no-interpolate")
	return real, raw, values, err
}

// The tracked .env variables `text` names, added to `used` ({name: file}).
func named(text string, values map[string]string, used map[string]string) bool {
	found := false
	// Compose accounts for escaped dollars and references inside defaults without resolving any values.
	for name := range template.ExtractVariables(map[string]any{"value": text}, nil) {
		if _, ok := values[name]; ok {
			used[name], found = ".env", true
		}
	}
	return found
}

func emit(value any) {
	encoder := json.NewEncoder(os.Stdout)
	encoder.SetEscapeHTML(false)
	if err := encoder.Encode(value); err != nil {
		fail(err)
	}
}

// With `--compose <file>...`, each service's build of the Compose model of the files in the working folder (`models`),
// its paths relative to that folder: {builds: [{service, dockerfile, context, args, target, stages, dockerignore,
// excluded, dotenv, profiles}], errors: [{service, dockerfile, error}]}, a build whose Dockerfile or ignore file does
// not read an error; otherwise {stages, dockerignore, excluded}, the context the Dockerfile's folder. `dockerignore` and
// `excluded` (`ignored`) only where an ignore file is, `profiles` only for a service a profile starts. A value of the
// tracked .env never reaches the output: an argument or a target that names one of its variables is that `${NAME}`,
// which the stage's container interpolates; a context or a Dockerfile that does is read where it names a path of the
// checkout, else it is an error naming the variable; `dotenv` ({name: file}) names those variables.
func main() {
	if len(os.Args) >= 3 && os.Args[1] == "--cli" {
		cli(os.Args[2:])
		return
	}
	if len(os.Args) >= 3 && os.Args[1] == "--compose" {
		root := os.Getenv("DAODAN_COPY") // the copy of the checkout
		if root == "" {
			root = "/work"
		}
		model, raw, values, err := models(os.Args[2:], root)
		if err != nil {
			fail(err)
		}
		here, _ := os.Getwd()
		dotenv, _ := filepath.Rel(root, filepath.Join(here, ".env"))
		names := make([]string, 0, len(model.Services))
		for name := range model.Services {
			names = append(names, name)
		}
		sort.Strings(names)
		builds, unread := []map[string]any{}, []map[string]string{}
		for _, name := range names {
			build, said := model.Services[name].Build, raw.Services[name].Build
			if build == nil {
				continue
			}
			if said == nil {
				said = build
			}
			used := map[string]string{}
			file := build.Dockerfile
			if file == "" {
				file = "Dockerfile"
			}
			if !filepath.IsAbs(file) {
				file = filepath.Join(build.Context, file)
			}
			// A context or a Dockerfile a tracked .env names is read where it names a path of the checkout, which
			// the fact may say: the copy holds only what Git tracks or the snapshot records.
			if named(said.Context+" "+said.Dockerfile, values, used) {
				for _, path := range []string{build.Context, file} {
					rel, relErr := filepath.Rel(root, filepath.Clean(path))
					if _, missing := os.Stat(path); relErr != nil || rel == ".." || strings.HasPrefix(rel, "../") ||
						missing != nil {
						variables := make([]string, 0, len(used))
						for variable := range used {
							variables = append(variables, variable)
						}
						sort.Strings(variables)
						err = fmt.Errorf("%s of %s gives no file or folder of the checkout",
							strings.Join(variables, ", "), filepath.ToSlash(dotenv))
					}
				}
			}
			// A list item can interpolate the key itself. Never publish a name
			// or a value from a tracked file as part of the argument name.
			for key := range said.Args {
				if strings.Contains(key, "$") && named(key, values, used) {
					err = errors.New("a build argument name depends on a tracked .env variable")
					break
				}
			}
			if err != nil {
				df := said.Dockerfile
				if df == "" {
					df = "Dockerfile"
				}
				unread = append(unread, map[string]string{"service": name, "dockerfile": df,
					"error": err.Error()})
				err = nil
				continue
			}
			given := map[string]string{}
			for key, value := range build.Args {
				if value == nil {
					continue
				}
				given[key] = *value
				if text := said.Args[key]; text != nil && named(*text, values, used) {
					given[key] = *text // the variable, which the stage's container interpolates
				} else if _, tracked := values[key]; text == nil && tracked {
					used[key] = ".env"
					given[key] = "${" + key + "}"
				}
			}
			target := build.Target
			if named(said.Target, values, used) {
				target = said.Target
			}
			context, _ := filepath.Rel(here, build.Context)
			dockerfile, _ := filepath.Rel(here, file)
			stages, err := read(file, given)
			var ignore string
			var excluded []string
			if err == nil {
				ignore, excluded, err = ignored(build.Context, file)
			}
			if err != nil {
				unread = append(unread, map[string]string{"service": name, "dockerfile": filepath.ToSlash(dockerfile),
					"error": err.Error()})
				continue
			}
			item := map[string]any{"service": name, "dockerfile": filepath.ToSlash(dockerfile),
				"context": filepath.ToSlash(context), "args": given, "target": target, "stages": stages}
			for variable := range used {
				used[variable] = filepath.ToSlash(dotenv)
			}
			if len(used) > 0 {
				item["dotenv"] = used
			}
			if profiles := model.Services[name].Profiles; len(profiles) > 0 {
				item["profiles"] = profiles
			}
			if ignore != "" {
				ignore, _ = filepath.Rel(here, ignore)
				item["dockerignore"], item["excluded"] = filepath.ToSlash(ignore), excluded
			}
			builds = append(builds, item)
		}
		emit(map[string]any{"builds": builds, "errors": unread})
		return
	}
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, "usage: daodan-dockerfile <Dockerfile> <build arguments as JSON> | --compose <compose file>...")
		os.Exit(2)
	}
	given := map[string]string{}
	if err := json.Unmarshal([]byte(os.Args[2]), &given); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	stages, err := read(os.Args[1], given)
	if err != nil {
		fail(err)
	}
	out := map[string]any{"stages": stages}
	ignore, excluded, err := ignored(filepath.Dir(os.Args[1]), os.Args[1])
	if err != nil {
		fail(err)
	}
	if ignore != "" {
		out["dockerignore"], out["excluded"] = filepath.ToSlash(ignore), excluded
	}
	emit(out)
}

// What `ignored` left out of each context with each ignore file in this run: the services of a Compose file that
// share a context walk it once.
var exclusions = map[[2]string][]string{}

// The ignore file BuildKit reads for the Dockerfile at `dockerfile` built from `context` (its frontend's
// dockerui: `<Dockerfile>.dockerignore` beside it, else the context's .dockerignore, read with ignorefile.ReadAll),
// "" for none, and the paths of the context it leaves out, relative to it: what fsutil's walk with those exclude
// patterns (patternmatcher, at the version BuildKit pins) does not send, a folder it skips whole ending in "/".
func ignored(context, dockerfile string) (string, []string, error) {
	file := dockerfile + ".dockerignore"
	data, err := os.ReadFile(file)
	if errors.Is(err, fs.ErrNotExist) {
		file = filepath.Join(context, ".dockerignore")
		data, err = os.ReadFile(file)
	}
	if errors.Is(err, fs.ErrNotExist) {
		return "", nil, nil
	} else if err != nil {
		return "", nil, err
	}
	key := [2]string{context, file}
	if excluded, ok := exclusions[key]; ok {
		return file, excluded, nil
	}
	patterns, err := ignorefile.ReadAll(bytes.NewReader(data))
	if err != nil {
		return "", nil, err
	}
	excluded := []string{}
	if len(patterns) == 0 {
		return file, excluded, nil
	}
	matcher, err := patternmatcher.New(patterns)
	if err != nil {
		return "", nil, err
	}
	// As fsutil: a folder that matches is skipped whole when every exception is a plain path (no pattern
	// character but a trailing /* or /**) and none of them lies inside it; otherwise each of its paths is matched.
	prefixes := true
	for _, pattern := range matcher.Patterns() {
		if pattern.Exclusion() && strings.ContainsAny(withoutTrailingGlob(pattern), `*[]?^\`) {
			prefixes = false
		}
	}
	err = filepath.WalkDir(context, func(path string, entry fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		rel, err := filepath.Rel(context, path)
		if err != nil || rel == "." {
			return err
		}
		matched, err := matcher.MatchesOrParentMatches(rel)
		if err != nil || !matched {
			return err
		}
		if !entry.IsDir() {
			excluded = append(excluded, filepath.ToSlash(rel))
			return nil
		}
		if !prefixes {
			return nil
		}
		inside := rel + string(filepath.Separator)
		for _, pattern := range matcher.Patterns() {
			if pattern.Exclusion() && strings.HasPrefix(withoutTrailingGlob(pattern)+string(filepath.Separator), inside) {
				return nil
			}
		}
		excluded = append(excluded, filepath.ToSlash(rel)+"/")
		return filepath.SkipDir
	})
	if err == nil {
		exclusions[key] = excluded
	}
	return file, excluded, err
}

func withoutTrailingGlob(pattern *patternmatcher.Pattern) string {
	text := strings.TrimSuffix(pattern.String(), string(filepath.Separator)+"**")
	return strings.TrimSuffix(text, string(filepath.Separator)+"*")
}

// BuildKit's Unmatched includes lookups that a shell default filled. Probe by lookup, since the same name can
// have a default in one position and no value in another. BuildKit evaluates nested words before their operators.
type baseProbe struct {
	*variables
	count int
	fill  map[int]bool
	value string
	name  string
}

func (p *baseProbe) Get(key string) (string, bool) {
	if value, ok := p.variables.Get(key); ok {
		return value, true
	}
	index := p.count
	p.count++
	if p.fill[index] {
		p.name = key
		return p.value, true
	}
	return "", false
}

// BuildKit's SkipUnsetEnv renders an unset lookup with its operator, even if the fallback
// expands to nothing. Ask compose-go about this one expansion: with an absent key its
// replacement is applied only for a fallback. ExtractVariables would merge repeated names.
func emptyDefault(lex *shell.Lex, word, kept string, probe *baseProbe) bool {
	lex.SkipUnsetEnv = true
	defer func() { lex.SkipUnsetEnv = false }()
	marked, _, err := lex.ProcessWord(word, &baseProbe{variables: probe.variables, fill: probe.fill, value: probe.value})
	before, after, ok := strings.Cut(marked, probe.value)
	rest, left := strings.CutPrefix(kept, before)
	lookup, right := strings.CutSuffix(rest, after)
	if err != nil || !ok || !left || !right {
		return false
	}
	applied := false
	check := func(text string, mapping template.Mapping, cfg *template.Config) (string, error) {
		value, used, err := template.DefaultReplacementAppliedFunc(text, mapping, cfg)
		applied = used && value == ""
		return value, err
	}
	_, err = template.SubstituteWithOptions(lookup, probe.variables.Get, template.WithoutLogging, template.WithReplacementFunction(check))
	return err == nil && applied
}

// An empty substitution inserts the probe into the original expansion. A non-empty default replaces
// text instead, and a lookup in an unused branch inserts nothing. The marker cannot occur in an image reference.
func missingBaseArgs(lex *shell.Lex, word, expanded string, meta *variables) (map[int]bool, map[string]struct{}) {
	missing, names := map[int]bool{}, map[string]struct{}{}
	emptied, emptiedNames := map[int]bool{}, map[string]struct{}{}
	lex.SkipUnsetEnv = true
	kept, _, _ := lex.ProcessWord(word, meta)
	lex.SkipUnsetEnv = false
	for i := 0; ; i++ {
		probe := &baseProbe{variables: meta, fill: map[int]bool{i: true}, value: "\x00"}
		result, err := lex.ProcessWordWithMatches(word, probe)
		before, after, inserted := strings.Cut(result.Result, probe.value)
		if err == nil && probe.name != "" && inserted && before+after == expanded {
			if emptyDefault(lex, word, kept, probe) {
				emptied[i], emptiedNames[probe.name] = true, struct{}{}
			} else {
				missing[i], names[probe.name] = true, struct{}{}
			}
		}
		if i+1 >= probe.count {
			break
		}
	}
	if len(missing) == 0 { // only empty defaults are left to complete the reference: `node:${TAG:-}` names TAG
		return emptied, emptiedNames
	}
	return missing, names
}

// Expand only the missing lookups with two different words. A missing tag leaves the parsed repository unchanged.
func oneRepository(lex *shell.Lex, word string, meta *variables, missing map[int]bool) bool {
	found := map[string]bool{}
	for _, value := range []string{"a", "b"} {
		scope := &baseProbe{variables: meta, fill: missing, value: value}
		result, err := lex.ProcessWordWithMatches(word, scope)
		if err != nil {
			return false
		}
		named, err := reference.ParseNormalizedNamed(result.Result)
		if err != nil {
			return false
		}
		found[named.Name()] = true
	}
	return len(found) == 1
}

// The stages of the Dockerfile at `path` as BuildKit reads them with the build arguments `given`.
func read(path string, given map[string]string) ([]stage, error) {
	source, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer source.Close()
	parsed, err := parser.Parse(source)
	if err != nil {
		return nil, err
	}
	stages, metaArgs, err := instructions.Parse(parsed.AST, linter.New(&linter.Config{}))
	if err != nil {
		return nil, err
	}
	lex := shell.NewLex(parsed.EscapeToken)
	// The arguments before the first FROM: a given value replaces the default, as `--build-arg` does.
	meta := &variables{values: map[string]string{}}
	for _, arg := range metaArgs {
		for _, kv := range arg.Args {
			if value, ok := given[kv.Key]; ok {
				meta.set(kv.Key, value)
			} else if kv.Value != nil {
				result, _ := lex.ProcessWordWithMatches(*kv.Value, meta)
				meta.set(kv.Key, result.Result)
			}
		}
	}
	names, out, ends := map[string]int{}, []stage{}, map[int]*variables{}
	for index, st := range stages {
		base, expandErr := lex.ProcessWordWithMatches(st.BaseName, meta)
		start, _ := lines(st.Location)
		item := stage{Name: st.Name, Base: base.Result, Line: start, Platform: st.Platform, Commands: []command{}}
		// A variable left without a value names the stage's gap only where the base is no image reference: one whose
		// shell default (`${X:-docker.io}`) filled it is BuildKit's base all the same. Where the repository then depends
		// on such a variable, what is left names no image, so the base is empty, as where the name expands to nothing;
		// an earlier stage of that name is still the base, and a base whose tag alone lacks a value keeps it.
		if _, err := reference.ParseNormalizedNamed(base.Result); err != nil && len(base.Unmatched) > 0 {
			if expandErr != nil { // a required argument failed expansion: keep the names BuildKit reported
				item.Base = ""
			} else {
				var missing map[int]bool
				missing, base.Unmatched = missingBaseArgs(lex, st.BaseName, base.Result, meta)
				if _, earlier := names[strings.ToLower(base.Result)]; !earlier && !oneRepository(lex, st.BaseName, meta, missing) {
					item.Base = ""
				}
			}
			for name := range base.Unmatched {
				item.Unmatched = append(item.Unmatched, name)
			}
			sort.Strings(item.Unmatched)
		}
		scope := &variables{values: map[string]string{}}
		if parent, ok := names[strings.ToLower(base.Result)]; ok { // stage names are case-insensitive
			item.BaseStage = &parent
			scope = ends[parent].clone()
		}
		for _, cmd := range st.Commands {
			first, last := lines(cmd.Location())
			entry := command{Kind: cmd.Name(), Line: first, EndLine: last, Original: fmt.Sprint(cmd)}
			unmatched := map[string]struct{}{}
			expand := func(word string) (string, error) {
				result, err := lex.ProcessWordWithMatches(word, scope)
				for name := range result.Unmatched {
					unmatched[name] = struct{}{}
				}
				return result.Result, err
			}
			if c, ok := cmd.(*instructions.ArgCommand); ok {
				// BuildKit's ARG: a given value, else the default, else the meta argument of that name.
				for _, kv := range c.Args {
					var value *string
					if v, ok := given[kv.Key]; ok {
						value = &v
					} else if kv.Value != nil {
						v, _ := expand(*kv.Value)
						value = &v
					} else if v, ok := meta.Get(kv.Key); ok {
						value = &v
					}
					if value != nil {
						scope.set(kv.Key, *value)
					}
					entry.Args = append(entry.Args, map[string]*string{kv.Key: value})
				}
			} else if c, ok := cmd.(instructions.SupportsSingleWordExpansion); ok {
				if err := c.Expand(expand); err != nil {
					return nil, fmt.Errorf("line %d: %w", first, err)
				}
			}
			switch c := cmd.(type) {
			case *instructions.RunCommand:
				prepend := c.PrependShell
				entry.Cmd, entry.Shell, entry.Flags = c.CmdLine, &prepend, c.FlagsUsed
				for _, f := range c.Files {
					entry.Files = append(entry.Files, file{Name: f.Name, Data: f.Data})
				}
				for _, m := range instructions.GetMounts(c) {
					entry.Mounts = append(entry.Mounts, mount{Type: string(m.Type), Target: m.Target,
						Source: m.Source, From: m.From, ID: m.CacheID, Required: m.Required})
				}
				entry.Network, entry.Security = instructions.GetNetwork(c), instructions.GetSecurity(c)
			case *instructions.CopyCommand:
				entry.Sources, entry.Dest, entry.From = c.SourcePaths, c.DestPath, c.From
				entry.Chown, entry.Chmod = c.Chown, c.Chmod
				if c.Parents {
					entry.Flags = append(entry.Flags, "parents")
				}
				if c.Link {
					entry.Flags = append(entry.Flags, "link")
				}
				if len(c.ExcludePatterns) > 0 {
					entry.Flags = append(entry.Flags, "exclude")
				}
				for _, content := range c.SourceContents {
					entry.Files = append(entry.Files, file{Name: content.Path, Data: content.Data})
				}
			case *instructions.AddCommand:
				entry.Sources, entry.Dest, entry.Chown, entry.Chmod = c.SourcePaths, c.DestPath, c.Chown, c.Chmod
				if c.Link {
					entry.Flags = append(entry.Flags, "link")
				}
				if len(c.ExcludePatterns) > 0 {
					entry.Flags = append(entry.Flags, "exclude")
				}
				if c.Checksum != "" {
					entry.Flags = append(entry.Flags, "checksum")
				}
				for _, content := range c.SourceContents {
					entry.Files = append(entry.Files, file{Name: content.Path, Data: content.Data})
				}
			case *instructions.EnvCommand:
				for _, kv := range c.Env {
					scope.set(kv.Key, kv.Value)
					entry.Env = append(entry.Env, [2]string{kv.Key, kv.Value})
				}
			case *instructions.WorkdirCommand:
				entry.Path = c.Path
			case *instructions.UserCommand:
				entry.User = c.User
			case *instructions.ShellCommand:
				entry.ShellForm = c.Shell
			case *instructions.ExposeCommand: // BuildKit expands EXPOSE when it dispatches it (dispatchExpose)
				for _, port := range c.Ports {
					result, err := lex.ProcessWordWithMatches(port, scope)
					if err != nil {
						return nil, fmt.Errorf("line %d: %w", first, err)
					}
					for name := range result.Unmatched {
						unmatched[name] = struct{}{}
					}
					entry.Ports = append(entry.Ports, result.Words...)
				}
			}
			for name := range unmatched {
				entry.Unmatched = append(entry.Unmatched, name)
			}
			sort.Strings(entry.Unmatched)
			item.Commands = append(item.Commands, entry)
		}
		ends[index] = scope
		if st.Name != "" {
			names[strings.ToLower(st.Name)] = index
		}
		out = append(out, item)
	}
	return out, nil
}

// With `--cli <word>...`, a `docker` command as Buildx's own `build` command reads it: the words it is called by (its
// path, `docker buildx build`, and the aliases it declares: `docker build`, `docker image build`...) and its flags,
// parsed by its own flag set; the command is never run, and no engine is reached. For a build, {dockerfile, context,
// target, args, stages, dockerignore, excluded} as the Dockerfile mode prints them, paths relative to the working
// folder; {} for a command that is no build; an error for a build whose context or Dockerfile is no file of the
// checkout (a URL, `-`, a path outside it). An argument given without a value takes it from the environment, which
// is not the CI's: it is left out.
func cli(words []string) {
	dockerCli, err := dockercli.NewDockerCli()
	if err != nil {
		fail(err)
	}
	build, _, err := commands.NewRootCmd("buildx", false, dockerCli).Find([]string{"build"})
	if err != nil {
		fail(err)
	}
	called := append([]string{"docker " + build.CommandPath()}, strings.Split(build.Annotations["aliases"], ", ")...)
	var rest []string
	found := false
	for _, alias := range called {
		head := strings.Fields(alias)
		if len(head) > 0 && len(words) >= len(head) && strings.Join(words[:len(head)], " ") == strings.Join(head, " ") {
			rest, found = words[len(head):], true
			break
		}
	}
	if !found {
		emit(map[string]any{})
		return
	}
	if err := build.ParseFlags(rest); err != nil {
		fail(err)
	}
	if len(build.Flags().Args()) != 1 {
		fail(fmt.Errorf("%s takes one context, given %d", build.CommandPath(), len(build.Flags().Args())))
	}
	root := os.Getenv("DAODAN_COPY")
	if root == "" {
		root = "/work"
	}
	here, _ := os.Getwd()
	context := filepath.Join(here, build.Flags().Args()[0])
	file, _ := build.Flags().GetString("file")
	if file == "" {
		file = filepath.Join(context, "Dockerfile")
	} else if !filepath.IsAbs(file) {
		file = filepath.Join(here, file) // the CLI's: relative to the folder it runs in
	}
	for _, path := range []string{context, file} {
		rel, relErr := filepath.Rel(root, path)
		if _, missing := os.Stat(path); relErr != nil || rel == ".." || strings.HasPrefix(rel, "../") || missing != nil {
			fail(fmt.Errorf("%s is no file or folder of the checkout", filepath.ToSlash(path)))
		}
	}
	given := map[string]string{}
	values, _ := build.Flags().GetStringArray("build-arg")
	for _, value := range values {
		if key, text, ok := strings.Cut(value, "="); ok {
			given[key] = text
		}
	}
	target, _ := build.Flags().GetString("target")
	stages, err := read(file, given)
	if err != nil {
		fail(err)
	}
	ignore, excluded, err := ignored(context, file)
	if err != nil {
		fail(err)
	}
	relContext, _ := filepath.Rel(here, context)
	relFile, _ := filepath.Rel(here, file)
	out := map[string]any{"dockerfile": filepath.ToSlash(relFile), "context": filepath.ToSlash(relContext),
		"target": target, "args": given, "stages": stages}
	if ignore != "" {
		ignore, _ = filepath.Rel(here, ignore)
		out["dockerignore"], out["excluded"] = filepath.ToSlash(ignore), excluded
	}
	emit(out)
}
