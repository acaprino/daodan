# Who starts the person's WSL distribution

## Question

Daodan never starts the person's distributions: every `wsl.exe` it runs names `daodan-kiri`. On a hosted Windows with
WSL 3.0.5 the distribution that stands for the person's (`wsl --install Debian --no-launch`) was stopped, and was on a
few seconds after Daodan turned its own on. Does Daodan start it, or WSL?

## Method

[`test_neighbour.py`](test_neighbour.py), one case per run, each on a new machine: a start can happen once only.

| Case | What is done after the installation |
| --- | --- |
| `idle` | Nothing |
| `bare` | Another distribution is imported and started with WSL's own command line: no Kiri, none of Daodan's names |
| `daodan` | Daodan turns its machine on (`machine.Machine.start`) |

For 75 seconds it prints, with the time, each change of `wsl --list --running`, every program that Windows starts with
its command line and its parent, and what runs in Debian when it appears.

**Decision rule, written before the runs.** Daodan is the cause only if Debian starts in `daodan` and not in `bare`, or if
a program that Daodan started names Debian. If it starts in `idle` or `bare` too, the cause is WSL.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/wsl-neighbour/test_neighbour.py -k bare'
```

## Result

Not measured yet.
