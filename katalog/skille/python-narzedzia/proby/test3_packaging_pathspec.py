from packaging.version import Version
from packaging.specifiers import SpecifierSet
print(Version("2.5.3") > Version("2.4.0"))
spec = SpecifierSet(">=1.0,<3.0")
print("2.5.3" in spec)

import pathspec
spec2 = pathspec.PathSpec.from_lines("gitwildmatch", ["*.pyc", "__pycache__/", "!keep.pyc"])
print(spec2.match_file("a/b/c.pyc"), spec2.match_file("keep.pyc"), spec2.match_file("src/main.py"))
