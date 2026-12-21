# Withhold a PKCS#12 key store whole, and name what stays unread

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

The secret check reads text. A PKCS#12 key store (`.p12`, `.pfx`) holds a private key encrypted under a password that
projects often state in their own configuration, so no rule finds anything in it. Three of the 80 projects of the
secret detection corpus track one. During a review, Read could open it and the review page could show its lines.

## Decision

- A file that is a PKCS#12 key store is withheld whole wherever Daodan hands over a file's content. The review guard
  refuses to read or search it, at the review's start and live (`review_guard.scan_target`, `_scan_read_live`), and
  the review page shows none of its lines (`review_html.render`).
- `secret_mask.key_store` tells it by its first bytes, as RFC 7292 writes a `PFX`. Its name decides nothing, and the
  file stays in the walk and in the container copy like any other.
- Of any other binary the check reads the text it holds in clear. Its compressed or encrypted parts are a limit,
  written among the known secret holes. Another format gets the same treatment once two projects of a measure hold one.

## Alternatives considered

- Betterleaks's `pkcs12-file`, in the pinned catalogue: it reads the path alone. A text file can carry the name, and
  Java writes PKCS#12 stores under any name.
- `load_pkcs12` of cryptography, the official reader: it derives a key with the iteration count the file gives before
  it says that a password is wrong. Ten million iterations took 1.4 s and the field has no bound, so a file could hold
  the guard for minutes.
- `cryptography.hazmat.asn1`: it reads DER alone, while the RFC allows BER, and it came with version 47, while
  `pyproject.toml` takes 43.
- Refuse every binary the check cannot read: it would hide the images and fonts a review can need.

## Consequences

- A store that holds only certificates is withheld too: without its password nothing tells it apart.
- A Grep of a folder that holds a store must exclude it, as for any forbidden file.
- A store in base64 inside a text goes as written, and so does a store of another format.
- A command that prints a store leaves its bytes in the log decoded as text. What UTF-8 refuses is lost, so the store no
  longer opens from there.

## Evidence

- [Each format at each channel](../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026)
- [Channel tests](../../tests/test_secrets_channels.py)
- [RFC 7292, section 4](https://www.rfc-editor.org/rfc/rfc7292#section-4)

## Related

- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Run the rule catalogues in Daodan's own engine](2026-12-16-run-the-rule-catalogues-in-daodans-own-engine.md)
