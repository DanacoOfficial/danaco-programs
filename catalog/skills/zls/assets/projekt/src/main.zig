// skill: zls · danaco-id: danaco-id-0923 · program: zls · plik: assets/projekt/src/main.zig
const std = @import("std");
const obliczenia = @import("obliczenia.zig");

pub fn main() void {
    std.debug.print("{d:.2}\n", .{obliczenia.netto(123.0, 0.23)});
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `zls` · danaco-id-0923 · plik `assets/projekt/src/main.zig`
