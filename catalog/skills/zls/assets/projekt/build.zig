// skill: zls · danaco-id: danaco-id-0923 · program: zls · plik: assets/projekt/build.zig
const std = @import("std");
pub fn build(b: *std.Build) void {
    const mod = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = b.standardTargetOptions(.{}),
        .optimize = b.standardOptimizeOption(.{}),
    });
    b.installArtifact(b.addExecutable(.{ .name = "projekt", .root_module = mod }));
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `zls` · danaco-id-0923 · plik `assets/projekt/build.zig`
