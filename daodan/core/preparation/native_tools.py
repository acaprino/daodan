"""Standalone installer executed with isolated Python inside Kiri. Only standard library modules are available.

mise's gcc-arm-none-eabi feed stops at 13.3. Arm publishes later releases on its official GitLab.
vcpkg needs both a verified executable and the ports checkout that its manifest resolver reads.
"""
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen


ARM = "https://gitlab.arm.com/tooling/gnu-toolchains-for-arm.git"
ARM_FILES = "https://gitlab.arm.com/api/v4/projects/tooling%2Fgnu-toolchains-for-arm/packages/generic/gnu-toolchain"
VCPKG = "https://api.github.com/repos/microsoft/vcpkg-tool/releases"
PORTS = "https://github.com/microsoft/vcpkg"


def download(url: str, checksum: str, target: Path) -> None:
    """Verify the publisher's SHA-256 before exposing an executable or unpacking an archive."""
    digest = hashlib.sha256()
    with tempfile.NamedTemporaryFile(dir=target.parent) as temp:
        with urlopen(url, timeout=120) as response:
            while chunk := response.read(1024 * 1024):
                digest.update(chunk)
                temp.write(chunk)
        if digest.hexdigest() != checksum:
            raise ValueError(f"SHA-256 mismatch for {target.name}")
        temp.flush()
        target.hardlink_to(temp.name)


def git(*args: str) -> list[str]:
    return subprocess.check_output(["git", *args], text=True).splitlines()


def arm_release(version: str) -> bool:
    major, _, minor = version.partition(".")
    minor, _, release = minor.lower().partition(".rel")
    return version.isascii() and all(x.isdecimal() for x in (major, minor, release))


def arm(request: str, tools: Path, bin_dir: Path) -> str:
    if request == "latest":
        refs = git("ls-remote", "--refs", "--heads", "--sort=-version:refname", ARM, "refs/heads/releases/*")
        versions = (row.partition("refs/heads/releases/")[2] for row in refs)
        request = next(filter(arm_release, versions), "")
    if not arm_release(request):
        raise ValueError("Expected an Arm release such as 16.2.rel1")
    folder = f"arm-gnu-toolchain-{request}-x86_64-arm-none-eabi"
    url = f"{ARM_FILES}/{request}/{folder}.tar.xz"
    with urlopen(url + ".sha256asc", timeout=30) as data:
        checksum, name = data.read(512).decode("ascii").split()
    if name != folder + ".tar.xz":
        raise ValueError("Arm checksum names a different archive")
    with tempfile.TemporaryDirectory(dir=tools) as temp:
        archive = Path(temp) / name
        download(url, checksum, archive)
        subprocess.run(["tar", "--no-same-owner", "-xJf", str(archive), "-C", str(tools)], check=True)
    programs = tools / folder / "bin"
    if not (programs / "arm-none-eabi-gcc").is_file():
        raise ValueError("Arm release does not provide the requested compiler")
    for path in programs.glob("arm-none-eabi-*"):
        (bin_dir / path.name).symlink_to(path)
    return request


def ports(root: Path) -> None:
    """Keep the released ports for unversioned projects and the full version history for explicit baselines."""
    # Checking out HEAD up front lets Git batch the blobs for the versions directory.
    git("clone", "-q", "--filter=blob:none", PORTS, str(root))
    tags = git("-C", str(root), "tag", "--sort=-version:refname", "--list",
               "20[0-9][0-9].[01][0-9].[0-3][0-9]")
    if not tags:
        raise ValueError("No stable vcpkg registry release")
    git("-C", str(root), "checkout", "-q", "--detach", "refs/tags/" + tags[0])
    git("-C", str(root), "checkout", "-q", "origin/HEAD", "--", "versions")
    (root / ".vcpkg-root").touch()


def vcpkg(request: str, tools: Path, bin_dir: Path) -> str:
    endpoint = "latest" if request == "latest" else "tags/" + date.fromisoformat(request).isoformat()
    with urlopen(f"{VCPKG}/{endpoint}", timeout=30) as response:
        release = json.load(response)
    tag = date.fromisoformat(release["tag_name"]).isoformat()
    if release["prerelease"] or release["draft"] or request not in ("latest", tag):
        raise ValueError("Expected the requested stable vcpkg-tool release")
    asset = next(a for a in release["assets"] if a["name"] == "vcpkg-glibc")
    root = tools / "vcpkg"
    ports(root)
    binary = root / "vcpkg"
    download(f"https://github.com/microsoft/vcpkg-tool/releases/download/{tag}/vcpkg-glibc",
             asset["digest"].removeprefix("sha256:"), binary)
    binary.chmod(0o755)
    (bin_dir / "vcpkg").symlink_to(binary)
    return tag


if __name__ == "__main__":
    tool, version, directory, binaries = sys.argv[1:]
    install = {"vcpkg": vcpkg, "arm-none-eabi": arm}[tool]
    selected = install(version, Path(directory), Path(binaries))
    print(f"DAODAN-RESOLVED {tool}@{selected}", file=sys.stderr)
