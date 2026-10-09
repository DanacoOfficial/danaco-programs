"""nakladka_vfs.py WYJ.yaml – nakładka VFS clang/lld bez rozróżniania wielkości liter dla Windows SDK i MSVC.
Każdy plik nagłówków i bibliotek dostaje wpis; clang (-ivfsoverlay) i lld-link (/vfsoverlay:) znajdą
<SpecStrings.h> przy pliku specstrings.h i kernel32.lib przy kernel32.Lib."""
import json, os, sys
SV = "10.0.28000.0"
S = "/danaco-nexus/danaco-programs/kod/msvc/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10"
M = "/danaco-nexus/danaco-programs/kod/msvc/rozpakowane/vs18/VC/Tools/MSVC/14.51.36231"
katalogi = [f"{S}/Include/{SV}/{k}" for k in ("ucrt", "um", "shared", "winrt")] + \
           [f"{S}/Lib/{SV}/{k}/x64" for k in ("ucrt", "um")] + [f"{M}/include", f"{M}/lib/x64"]
def drzewo(d):
    wpisy = []
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.isdir(p):
            wpisy.append({"name": n, "type": "directory", "contents": drzewo(p)})
        else:
            wpisy.append({"name": n, "type": "file", "external-contents": p})
    return wpisy
roots = [{"name": d, "type": "directory", "contents": drzewo(d)} for d in katalogi]
json.dump({"version": 0, "case-sensitive": "false", "roots": roots}, open(sys.argv[1], "w"))
print(sum(1 for _ in open(sys.argv[1])), "linia,", os.path.getsize(sys.argv[1]) // 1024, "kB")
