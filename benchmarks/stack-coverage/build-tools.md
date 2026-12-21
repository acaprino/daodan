# D03.2d · Build tools in the static scan

## Decision rule before measurement

Use the source revisions in [matrix.json](matrix.json) and the bundled scanner on
`6cd8b0e2a` (1.27.6-daodan.22). Require two independent projects for the same
missing declaration and a nearby negative before changing recognition. Read
only tracked files. Run the same fast scan again with the shipped replacement.
No project commands or native models. Keep any unsupported form explicit.

| Tool | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [pip](https://pip.pypa.io/en/stable/cli/pip_install/) | Explicit pip install command with a requirements input | A requirements file, text shown by echo, or uv pip |
| [Xcode](https://developer.apple.com/documentation/xcode/updating-your-xcode-project-configuration-file-format) | project.pbxproj directly inside a .xcodeproj bundle | Swift source or a loose project.pbxproj |
| [Nix](https://nix.dev/manual/nix/stable/command-ref/new-cli/nix3-flake.html) | flake.nix with flake inputs and outputs | A mention or an unrelated Nix expression |
| [SwiftPM](https://docs.swift.org/package-manager/PackageDescription/PackageDescription.html) | Package.swift with the tools directive and PackageDescription import | A SwiftUI import |
| [MSBuild](https://learn.microsoft.com/en-us/visualstudio/msbuild/project-element-msbuild) | XML Project root in a managed or Visual C++ project | Source code, an unrelated XML root or a solution alone |

Score only declared signs at the expected file and check the line when known.
Keep an absent input or failed scanner separate from a successful negative.
Read module recipients separately. An absent native model cannot confirm ownership.
Tool identity alone proves neither successful compilation nor a package version.
