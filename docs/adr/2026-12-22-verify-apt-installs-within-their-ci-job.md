# Verify APT installs within their CI job

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Kiri prepares an Ubuntu 24.04 image before the restore. A CI job can use
an older Ubuntu release, inherit a GitLab image or configure a package
archive first. Even a successful APT exit can leave a requested name
uninstalled. An observation then risks attributing a missing package to
the project.

## Decision

Keep the fixed preparation image. Use the Actions evaluator's chosen runner
and the GitLab job's effective image in `premap.renovate`. Report an explicit
incompatible target at the request. Treat `ubuntu-latest` as an unpinned
Ubuntu request. Preserve the existing applicability checks. Move only the
leading literal APT commands, using the Bash tree and the CI step order,
those the test's own step begins with included. `sudo`'s and debconf's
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
folder its shell is in and with the gap of a job on another platform. Name
those Daodan can neither run nor offer.

Install the recommended packages, as APT does by default and as a CI's
`apt-get install` does. A CI that writes `--no-install-recommends` gets a
superset of what it asks.

In `core.container.run_once`, use `preparation.system_packages.checked_install`
to check each exact name with the image's `dpkg-query`, and the name
without its `+` where dpkg has no record of the whole one. A missing or
unconfigured package fails its own step. Keep its name and the CI site
available to the person reviewing the run. Continue independent steps.

## Alternatives considered

- Selecting arbitrary CI images would change the preparation environment
  and grant unreviewed images a new execution path.
- Trusting only APT's exit status misses unresolved names. Parsing the
  install log would depend on tool versions and locales.
- A list of the programs that run APT cannot hold a project's own retry
  function. `system_packages.ELSEWHERE` lists the few that print it or run
  it elsewhere: a program missing there costs one gap.

## Consequences

A virtual package without an installed record under its requested name
remains unconfirmed. The recommended packages make an installation larger
and slower. A job with harmless commands before an install can
require review. This decision neither changes the inventory identity of
packages nor adds an advisory source.

## Evidence

[CI system packages](../../benchmarks/minimum-product/w3.md#ci-system-packages)

## Related

[Dockerfile offers](2026-12-22-offer-dockerfile-packages-only-by-explicit-selection.md)
