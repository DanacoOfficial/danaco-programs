// skill: zig
// danaco-id: danaco-id-0922
// program: zig
// plik: assets/build.zig
// Wzór build.zig dla Zig 0.16: program z modułem, kodem C, krokami run i test.
const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});

    const mod = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = target,
        .optimize = optimize,
        .link_libc = true,
    });
    mod.addCSourceFile(.{ .file = b.path("src/suma.c"), .flags = &.{"-std=c11"} });
    const exe = b.addExecutable(.{ .name = "program", .root_module = mod });
    b.installArtifact(exe);

    const run_cmd = b.addRunArtifact(exe);
    run_cmd.step.dependOn(b.getInstallStep());
    b.step("run", "Uruchom program").dependOn(&run_cmd.step);

    const testy = b.addTest(.{ .root_module = mod });
    b.step("test", "Uruchom testy").dependOn(&b.addRunArtifact(testy).step);
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `zig` · danaco-id-0922 · plik `assets/build.zig`
