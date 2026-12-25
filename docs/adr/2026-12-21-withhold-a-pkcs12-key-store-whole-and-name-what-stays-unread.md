# Withhold a PKCS#12 key store whole, and name what stays unread

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

The secret check reads text. A PKCS#12 key store (`.p12`, `.pfx`) holds a private key encrypted under a password that
projects often state in their own configuration, so no rule finds anything in it. Three of the 80 projects of the
secret detection corpus track one. During a review, Read could open it and the review page could show its lines.

## Decision

- A review withholds a PKCS#12 key store whole. The guard refuses to `Read` it (`review_guard._scan_read_live`) and
  names it among the findings of the review's start (`scan_target`), and the review page shows none of its lines
  (`review_html.render`).
- It is not among the forbidden files. A `Grep` prints no line of a binary, and a forbidden file would refuse every
  search of the folders above it. A store that ripgrep would read as text is refused to `Grep` by the live check.
- `secret_mask.key_store` tells it by its first bytes, as RFC 7292 writes a `PFX`. In a review its name decides nothing,
  and the file stays in the walk and in the container copy like any other. MCP has no source of a store because the
  snapshot does not record its usual extensions. Under the name of a text (`.txt`, `.json`) it would give its bytes.
- Of any other binary the check reads the text it holds in clear. Its compressed or encrypted parts are a limit,
  written among the known secret holes. Another format gets the same treatment once two projects of a measure hold one.

## Alternatives considered

- Betterleaks's `pkcs12-file`, in the pinned catalogue: it reads the path alone. A text file can carry the name, and
  Java writes PKCS#12 stores under any name.
- Secretlint's `gcp` check of a `.p12`, which reads the bytes and bounds the iterations: it tries one password,
  `notasecret`, so it tells only the stores Google writes.
- `load_pkcs12` of cryptography, the official reader: it derives a key with the iteration count the file gives before
  it says that a password is wrong. Ten million iterations took 1.4 s and the field has no bound, so a file could hold
  the guard for minutes.
- `cryptography.hazmat.asn1`: it reads DER alone, while the RFC allows BER, and it came with version 47, while
  `pyproject.toml` takes 43.
- Refuse every binary the check cannot read: it would hide the images and fonts a review can need.

## Consequences

- A store that holds only certificates is withheld too: without its password nothing tells it apart.
- A store in base64 inside a text goes as written, and so does a store of another format.
- A command that prints a store leaves its bytes in the log decoded as text. What UTF-8 refuses is lost, so the store no
  longer opens from there.

## Evidence

- [Each format at each channel](../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026)
- [Channel tests](../../tests/test_secrets_channels.py)
- [RFC 7292, section 4](https://www.rfc-editor.org/rfc/rfc7292#section-4)

## Related

- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Mask with one catalogue of pinned rule sources, run in Daodan's own engine](2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md)
