// Command why prints what SCALIBR's pnpm reader says of one lockfile. Temporary.
package main

import (
	"bytes"
	"context"
	"fmt"
	"os"
	"regexp"
	"strconv"
	"testing/fstest"

	cpb "github.com/google/osv-scalibr/binary/proto/config_go_proto"
	"github.com/google/osv-scalibr/extractor/filesystem"
	"github.com/google/osv-scalibr/extractor/filesystem/language/javascript/pnpmlock"
)

func main() {
	text, err := os.ReadFile(os.Args[1])
	if err != nil {
		panic(err)
	}
	folder := fstest.MapFS{"pnpm-lock.yaml": {Data: text}}
	info, _ := folder.Stat("pnpm-lock.yaml")
	reader, _ := pnpmlock.New(&cpb.PluginConfig{})
	found, err := reader.Extract(context.Background(), &filesystem.ScanInput{
		FS: folder, Path: "pnpm-lock.yaml", Info: info, Reader: bytes.NewReader(text),
	})
	fmt.Printf("%d bytes, %d packages, error: %v\n", len(text), len(found.Packages), err)
	lines := bytes.Split(text, []byte("\n"))
	for _, number := range regexp.MustCompile(`line (\d+)`).FindAllStringSubmatch(fmt.Sprint(err), 5) {
		at, _ := strconv.Atoi(number[1])
		for i := max(0, at-6); i < min(len(lines), at+5); i++ {
			fmt.Printf("%d: %s\n", i+1, lines[i])
		}
		fmt.Println("--")
	}
	fmt.Printf("%s\n", bytes.Join(lines[:min(len(lines), 12)], []byte("\n")))
}
