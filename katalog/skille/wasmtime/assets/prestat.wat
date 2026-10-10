;; skill: wasmtime
;; danaco-id: danaco-id-0912
;; program: wasmtime
;; plik: assets/prestat.wat
;; Zwraca kod wyjścia 0, gdy WASI udostępniło katalog (--dir), i 8, gdy go nie ma.
(module
  (import "wasi_snapshot_preview1" "fd_prestat_get" (func $prestat (param i32 i32) (result i32)))
  (import "wasi_snapshot_preview1" "proc_exit" (func $exit (param i32)))
  (memory (export "memory") 1)
  (func (export "_start")
    (call $exit (call $prestat (i32.const 3) (i32.const 0)))))

;; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
;; Skill `wasmtime` · danaco-id-0912 · plik `assets/prestat.wat`
