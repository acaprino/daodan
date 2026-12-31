package main

import (
	"encoding/json"
	"syscall/js"

	"github.com/google/osv-scalibr/log"
)

// silent drops SCALIBR's messages, which quote the lines of a lockfile. A file it could not read is marked `failed`.
type silent struct{}

func (silent) Errorf(string, ...any) {}
func (silent) Error(...any)          {}
func (silent) Warnf(string, ...any)  {}
func (silent) Warn(...any)           {}
func (silent) Infof(string, ...any)  {}
func (silent) Info(...any)           {}
func (silent) Debugf(string, ...any) {}
func (silent) Debug(...any)          {}

// main leaves the global `scalibr(path, text, path, text...)`, which answers with the JSON of the lockfiles it read,
// and waits for its calls.
func main() {
	log.SetLogger(silent{})
	js.Global().Set("scalibr", js.FuncOf(func(_ js.Value, args []js.Value) any {
		files := map[string][]byte{}
		for i := 0; i+1 < len(args); i += 2 {
			files[args[i].String()] = []byte(args[i+1].String())
		}
		found, err := Read(files)
		if err != nil {
			return js.Null()
		}
		answer, err := json.Marshal(found)
		if err != nil {
			return js.Null()
		}
		return string(answer)
	}))
	select {}
}
