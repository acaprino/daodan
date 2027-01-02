# Install a CI job's APT names on Daodan's image and check each one

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

Kiri prepares an Ubuntu 24.04 image before the restore. A CI job can use
another Ubuntu release, inherit a GitLab image or configure a package
archive first. Most package names are the same from one release to the
next, and a few are not. Even a successful APT exit can leave a requested
name uninstalled. An observation then risks attributing a missing package
to the project. The step that installs the packages often runs other
commands too, such as the `pip install` of the tools the tests start
with: a step held back for its release takes them away, and the tests do
not start.

## Decision

Keep the fixed preparation image. A job the suite runs in installs its
APT names on that image, whatever Ubuntu release or APT image the job
names: the release is no reason to hold a step back, and the check below
is what tells a name the image lacks. Use the Actions evaluator's chosen
runner and the GitLab job's effective image in `premap.mercury_ci`
(`_apt_target`). Where it is not Ubuntu 24.04, say it in the step's name
(`_install_step`), which the gap of a failed step carries, or in the gap
of the names Daodan does not move (`_apt_gap`). Treat
`ubuntu-latest` as an unpinned Ubuntu request. Never write an expression
or a private registry address there. Preserve the existing applicability
checks. Move only the leading literal APT commands, using the Bash tree
and the CI step order, those the test's own step begins with included. `sudo`'s and debconf's
usual spellings (`sudo -E`, `DEBIAN_FRONTEND=noninteractive`, `-qqy`) are
literal too, and so is a name that ends in `+` (`g++`): APT looks for the
whole name first and reads the `+` as an installation. A name that ends in
`-` stays refused, because APT reads a removal. Report a request that
cannot be lifted past an earlier command, and one Daodan does not read (a
condition, a redirection, a word the shell or the CI computes, the text of
`bash -c`, a program that runs APT such as `timeout` or a retry function, a
step in a shell or a folder Daodan does not run), with the names it shows
(`system_packages.unread`). An APT command that is printed or runs on
another machine (`echo`, `docker run`, `ssh`) is no request. Leave commands
within an existing GitLab shell in order.

Where several jobs run one suite, choose the installations of the first.
Offer the others', those their test step begins with included, each in the
folder its shell is in. Where the job names another image, say it once
beside each step whose names are only offered (`_apt_platform`). When
another job's step installs the same names, the offer goes and its
sentence with it. Name those Daodan can neither run nor offer.

Install the recommended packages, as APT does by default and as a CI's
`apt-get install` does. A CI that writes `--no-install-recommends` gets a
superset of what it asks.

In `core.container.run_once`, use `preparation.system_packages.checked_install`
to check each name on the image: `dpkg-query` for the package of that
name, then `dpkg-checkbuilddeps`, dpkg's own check of a dependency, for
one that provides it. Ubuntu 24.04 renamed several libraries (`libssl3`
is `libssl3t64`), and APT installs the new package for the old name. Try
the name without its `+` where neither knows the whole one. A missing or
unconfigured package fails its own step (`ci_step_failed`). Keep its
name, the CI site and the job's image available to the person reviewing
the run. Continue independent steps: the step's other commands and the
tests still run.

**Example.** The shop's CI job runs on `ubuntu-22.04`, and one step
installs `libssl-dev` with APT and `coverage` with pip. Daodan installs
`libssl-dev` on its Ubuntu 24.04 image, checks it with dpkg and runs the
pip line, so the tests start. If the step also asked for `libasound2`, a
name Ubuntu 22.04 has and Ubuntu 24.04 does not, APT would install
neither. The person sees that the step failed, with both names, APT's
message and «the CI installs on ubuntu-22.04, Daodan on Ubuntu 24.04».
The pip line and the tests still run.

## Alternatives considered

- Selecting arbitrary CI images would change the preparation environment
  and grant unreviewed images a new execution path.
- Holding back every step of a job on another release keeps a wrong name
  from failing, and loses the step's other commands with it. The check of
  each name already tells the one case from the other.
- Running only the step's other commands, without its APT names, starts
  the tests without libraries the job says they need.
- Trusting only APT's exit status misses unresolved names. Parsing the
  install log would depend on tool versions and locales.
- A list of the programs that run APT cannot hold a project's own retry
  function. `system_packages.ELSEWHERE` lists the few that print it or run
  it elsewhere: a program missing there costs one gap.

## Consequences

APT installs none of a step's names when it has no candidate for one of
them, so the tests start without the others too. The gap lists them all.
A name that exists on both releases installs the
version of Ubuntu 24.04, not the job's: the step's name says the job's
image and nothing compares the versions. The recommended packages make an
installation larger and slower. A job with harmless commands before an
install can require review. This decision neither changes the inventory
identity of packages nor adds an advisory source.

## Evidence

[CI system packages](../../benchmarks/minimum-product/w3.md#ci-system-packages).
The reader and the failed step: `tests/test_ci_prerequisites.py`,
`tests/test_findings_system_packages.py`, `tests/test_findings_ci_conditions.py`.
The real image, with a job on `ubuntu-20.04`: `tests/test_findings_ci.py`
(gate `MODULE_RUNTIME`).

## Related

[Dockerfile offers](2026-12-22-offer-dockerfile-packages-only-by-explicit-selection.md)
