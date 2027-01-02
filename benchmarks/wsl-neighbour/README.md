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

2 January 2027, `windows-2025`, WSL 3.0.5.0, kernel 6.18.58.1, Kiri 0.4.0, Daodan `1601c8f9`. In the three runs
`wsl --list --verbose` said that Debian was stopped, up to a second after its installation.

| Case | When Debian was on | Run |
| --- | --- | --- |
| `idle` | At the first reading, 33 seconds after the installation, before the test did anything. Off 9 seconds later | [53354560435](https://github.com/acaprino/daodan/actions/runs/53354560435) |
| `bare` | 30 seconds after the installation, in the same second in which a program started `wsl -u root -e ls`. Off 17 seconds later | [53354567800](https://github.com/acaprino/daodan/actions/runs/53354567800) |
| `daodan` | At the first reading, 15 seconds after the installation, before Daodan turned its machine on. Off 10 seconds later | [53354574766](https://github.com/acaprino/daodan/actions/runs/53354574766) |

**Daodan does not start it.** `wsl -u root -e ls` names no distribution, so it runs in the default one, Debian. Its parent
is not the test, and the trace has no start of that parent: it was running before. The rule above would call WSL the
cause. The run shows a program of the hosted machine instead, and which one it is stays unknown.

A reading of what runs therefore cannot say who started it. The machine's real test
(`test_the_real_machine_is_turned_on_and_off_by_hand_and_an_analysis_takes_it_over`) now reads the commands that Daodan
gives WSL: each one lists the distributions or names `daodan-kiri`. It [passes](https://github.com/acaprino/daodan/actions/runs/53355280030)
on Daodan `0da239bb`.
