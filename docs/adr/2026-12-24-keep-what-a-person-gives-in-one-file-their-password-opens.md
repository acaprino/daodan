# Keep what a person gives in one file their password opens

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

The values and the files a person gives to the starts stood in the clear in two files of the user's cache. Since Daodan
[asks for signing keys and logins](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md), they are worth more. The
operating system has a vault of its own, whose content does not open on another computer. The owner's decision of 24
December 2026: always and only one file, with a password the user chooses.

## Decision

- **One file.** `secrets.daodan-vault`, in the user's [shared folder](../reference/configuration.md#the-vault), holds every
  value and every file the person gave, for all the projects (`daodan/core/vault.py`). It is never in a project nor in a
  `.daodan`, so a map that is shared carries none of them.
- **One password.** The person chooses it when there is something to keep and types it at each opening of Daodan: in the
  window «Cassaforte» of the App or, when an analysis needs it first, in the conversation. Nobody can recover it.
- **Daodan does not keep the password.** The key made from it stays in the memory of the App until the App closes. An
  analysis receives the key when it starts and takes it out of its environment before it starts any other process.
- **No encryption of ours.** scrypt, with the cost OWASP asks, makes the key from the password. Fernet seals the content
  and refuses a file that was changed. Both are of the library `cryptography` (`daodan/core/sealing.py`, which also protects
  [a copy of a `.daodan`](2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md)).
- **The same values on another computer.** The person copies the file and types the same password. The values of a
  repository are found by its name (`owner/name`, in lower case however the address was written), so they serve its
  checkout there too.
- **Nothing is written without the password.** A person who gives a value and chooses no password uses it for that analysis
  alone, in its memory. The App keeps no value and no file until the vault is open.
- **A lost password.** The person starts again from an empty vault. The old file stays beside it, with a name that ends in
  `.old`, and opens again if the password is found and the file goes back to its place.
- **The files in the clear go.** What they held moves into the vault the first time it opens, and they are deleted.
  Of several checkouts of one repository the value of the checkout written last moves. A value the vault already has
  stays, unless the plain file was written after the vault. The
  [reference](../reference/configuration.md#the-vault) has an example.
- **A write never loses the file.** Each write is flushed to the disk before it takes the file's place, and waits for a
  program that holds the file open. A file that cannot be read at the moment of a write is an error, never an empty vault
  written over it.

The API key of a model engine stays where it was, in the
[vault of the operating system](../reference/configuration.md#the-deposit-of-secrets).

**Example.** Ada gives `SHOP_JWT_SECRET` to the shop's API and chooses the password of the vault. The next day Daodan asks
for it as it opens, and the API starts with the value. Ada changes computer, copies `secrets.daodan-vault` where the
window says and types the same password: the shop, analysed again there, has its value. A friend who receives the shop's
`.daodan` finds the name `SHOP_JWT_SECRET` in it and no value.

## Alternatives considered

- **The operating system's vault, alone or for the key of the file.** Its content stays on the computer. It would be a
  second place that a person must know about.
- **The values in the `.daodan`, encrypted.** That file is made to be shared, and each copy could be tried against
  passwords for ever.
- **A key kept in a file beside the vault.** Whoever copies the folder has both.
- **A password for each project.** One more thing to remember for each, and the answers of the person are few.
- **A file format of another program, such as KeePass or age.** A new dependency for one file nobody else opens.
  `cryptography` is already in the runtime.

## Consequences

- The password is asked at each opening of Daodan, once there is a vault. «Più tardi» leaves it closed until something needs
  it: the starts then lack the values, and the App says so.
- MCP and the command line do not open the vault. A start whose choice names a value of the person ends there with the
  gap of a value that is missing.
- Someone who takes the file can try passwords on it with no limit. The cost of each try and the length of the password are
  the only defence, so eight characters are the least and a longer phrase is better.
- While the vault is open, a program that reads the memory of the user's processes can read the key.
- Deleting a file in the clear does not wipe the disk under it.
- A folder that is not a checkout of the App is found by its path, which on another computer can differ.

## Evidence

- [`tests/test_vault.py`](../../tests/test_vault.py): the copy opened on another computer, the wrong password, the lost one,
  the key an analysis receives, the files in the clear
- [`tests/test_kiri_dotenv.py`](../../tests/test_kiri_dotenv.py) (`test_start_dialogue_vault_secret_reaches_kiri_start_without_leaking`,
  Modal Kiri `0.3.2` [`ap-TCY0uCSUeiDD8WYO3WqrRd`](https://modal.com/apps/alfio-caprino/main/ap-TCY0uCSUeiDD8WYO3WqrRd),
  25 December 2026): dialogue creates the encrypted vault, unlocks it after close with the password alone, and delivers
  the secret to a real Kiri container (`ready`) with zero plaintext leaks

## Related

- [Ask in the conversation for what a start needs](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)
- [Give a start the file a person chooses for a path its manifests name](2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
