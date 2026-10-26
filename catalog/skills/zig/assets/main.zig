// skill: zig
// danaco-id: danaco-id-0922
// program: zig
// plik: assets/main.zig
// Program próbny do assets/build.zig: wywołuje funkcję C suma().
const std = @import("std");
extern fn suma(a: c_int, b: c_int) c_int;

pub fn main() void {
    std.debug.print("suma={d}\n", .{suma(2, 3)});
}

test "suma z C" {
    try std.testing.expectEqual(@as(c_int, 5), suma(2, 3));
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `zig` · danaco-id-0922 · plik `assets/main.zig`
