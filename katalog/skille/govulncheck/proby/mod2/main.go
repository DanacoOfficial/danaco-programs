package main

import (
	"fmt"
	"golang.org/x/text/language"
)

func main() {
	tag, err := language.Parse("en-US-u-va-posix")
	fmt.Println(tag, err)
}
