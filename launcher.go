package main

import (
	"archive/zip"
	"bytes"
	_ "embed"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
)

//go:embed bundle.zip
var data []byte

func check(e error) {
	if e != nil {
		panic(e)
	}
}
func main() {
	d, e := os.MkdirTemp("", "Toolbox")
	check(e)
	defer os.RemoveAll(d)
	z, e := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	check(e)
	for _, f := range z.File {
		r, e := f.Open()
		check(e)
		w, e := os.Create(filepath.Join(d, filepath.Base(f.Name)))
		check(e)
		_, e = io.Copy(w, r)
		check(e)
		check(w.Close())
		r.Close()
	}
	c := exec.Command(filepath.Join(d, "python.exe"), "-B", "app.py")
	c.Dir = d
	c.Stdout = os.Stdout
	c.Stderr = os.Stderr
	c.Stdin = os.Stdin
	if e = c.Run(); e != nil {
		fmt.Println(e)
		fmt.Scanln()
	}
}
