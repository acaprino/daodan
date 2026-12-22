"""Compare Ubuntu's dependency declarations for Python distributions that load native code at runtime."""
from pathlib import Path
import tempfile

from daodan.core import container, egress, preparation

WHEELS = ("pyzbar==0.1.9", "python-magic==0.4.27", "pyenchant==3.2.2", "sounddevice==0.5.1")
READ = """
import apt
import importlib.metadata

cache = apt.Cache()
for dist in importlib.metadata.distributions(path=['/work/panel']):
    print(dist.name, dist.version, dist.metadata.get('Home-page'), dist.metadata.get_all('Project-URL'))
for name in ['python3-pyzbar', 'python3-magic', 'python3-enchant', 'python3-sounddevice']:
    if name not in cache:
        print(name, 'absent')
        continue
    pkg = cache[name].candidate
    print(name, pkg.source_name, pkg.version, pkg.homepage,
          [[item.name for item in group.or_dependencies] for group in pkg.get_dependencies('Depends')])
"""


def measure(work: Path) -> None:
    project = work / "source"
    project.mkdir()
    restore = ["/usr/bin/python3", "-I", "-m", "pip", "install", "--only-binary=:all:", "--no-deps",
               "--disable-pip-version-check", "--target=/work/panel", *WHEELS]
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            step = {"declared_in": "probe", "cwd": ".", "packages": ["python3-apt", "python3-pip"]}
            with container.beside([], {}, [step]):
                result = container.run_in_container(project, ["/usr/bin/python3", "-I", "-c", READ],
                    image=preparation.IMAGE, out_dir=work / "check", prepare=restore, env=preparation.ENV)
            for phase in ("prepare", "execute"):
                file = work / "check" / f"{phase}.log"
                if file.exists():
                    print(file.read_text(errors="replace")[-1250:])
            if result.get("exit_code") != 0:
                raise SystemExit(result.get("cause") or result["state"])
        finally:
            print("network_decisions", egress.answered(str(project)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        measure(Path(folder))
