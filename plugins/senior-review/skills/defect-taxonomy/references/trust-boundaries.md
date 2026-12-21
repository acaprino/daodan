# Trust Boundary Defects

Reference for the mechanisms by which authority crosses a boundary it should not. `security.md` lists defects by sink (what an input reaches); this file lists them by mechanism (why a control that exists does not hold). One mechanism appears in several domains: the routing table at the end names the owner of each form.

Load only the categories your role names. Patterns and fixes are leads; the common evidence rules govern applicability and severity. Every finding still needs the concrete boundary: the actor, the path, the control that is absent or fails, and what the actor obtains.

---

## Category T1: Control Parity

A control exists and one path to the same effect lacks it. CWE leads: 288, 424, 862, 863.

### T1.1 Sibling Without the Control
- **Pattern**: Handlers, methods, resolvers or consumers do the same kind of work on the same kind of object; one validates, authorizes, limits or audits and another does not.
- **Detection**: Group code by effect (same store written, same object read, same side effect) and list the control each member applies. The odd one out is a lead; confirm who reaches it and what they gain.
- **Fix**: Move the control to the layer the siblings share.

### T1.2 Second Path to the Same Effect
- **Pattern**: The control sits on the main route; the effect is also reachable through another hostname, alias, preview URL, port, API version, a retired or undocumented route still registered, an internal, batch, admin or import call, or another transport (stream, bulk, webhook, CLI).
- **Detection**: Start from the effect and enumerate every registration and caller that reaches it; compare with the place the control is enforced (middleware, gateway, edge function).
- **Fix**: Enforce at the effect, or remove the path.

### T1.3 Option Dropped on the Way
- **Pattern**: A control travels as an option, flag, header or context field (tenant scope, `verify`, read-only, dry-run, a limit) and is lost when the request is copied, merged with defaults, serialized into a job or rebuilt by a wrapper.
- **Detection**: Follow the option from where it is set through every copy, spread, serialization, retry and enqueue to the effect. Look for defaults applied after the merge.
- **Fix**: Make it a required typed field; fail when it is absent.

### T1.4 Helper Written for Trusted Input
- **Pattern**: A helper that builds a query, path, command or markup from its arguments assumes a validated or internal caller, and gains a caller that carries outside input.
- **Detection**: For helpers with no validation of their own, list the callers; find one reachable from outside without the check the helper assumes.
- **Fix**: Validate in the helper, or split the trusted and untrusted entry points.

### T1.5 Control on One Runtime Only
- **Pattern**: A policy is enforced in one implementation of a duplicated path: one network stack or client library, one platform build, the non-streaming response, the first attempt but not the retry or the fallback provider, one worker type.
- **Detection**: List the implementations of the path (per platform, per client, streaming and non-streaming, retry and fallback) and check that each applies the policy.
- **Fix**: One enforcement point shared by all of them.

### T1.6 Filtered Property Reached Indirectly
- **Pattern**: A filter hides or denies a field or relation by name, and another expression reaches the same data: an alias, a nested selection, a relation traversal, a sort, filter or aggregate on the hidden field, an export.
- **Detection**: For each denied property, list every other operator that accepts a field name and check that it consults the same policy.
- **Fix**: Apply the policy at data access, keyed by the field, not by the shape of the request.

### T1.7 Control Removed by a Change
- **Pattern**: On a changeset, a guard present in the base is absent or weaker in the candidate: a deleted validation, a widened allowlist, a lowered role, a new `skip` or `unsafe` flag, or code restored that an earlier security fix had removed.
- **Detection**: Read removed and relaxed conditions before added ones. Read the history of the removed lines and confirm that no equivalent control replaces them on the path.
- **Fix**: Restore the control or its equivalent, with a test that fails without it.

---

## Category T2: Defaults and Failure Direction

The control works when configured and when its inputs arrive; the unconfigured or failed state is the permissive one. CWE leads: 636, 1188, 1392, 489.

### T2.1 Unconfigured Is Open
- **Pattern**: With a setting absent, empty or unparseable the program is permissive: authentication is off unless a variable is set, verification is skipped when the key is missing, an empty allowlist admits everyone, an unset mode flag selects development behaviour.
- **Detection**: For each security-relevant setting read the branches for absent, empty, malformed and unknown values. Read the default, not the name of the flag. Then find a deployment path that does not supply the setting.
- **Fix**: Refuse to start, or deny.

### T2.2 Secret or Credential That Ships
- **Pattern**: The program runs with a literal when its configuration is absent: a fallback signing key, a default administrator password, a seeded account, a sample token. A lookup that raises on a missing value is safe; a lookup with a literal fallback runs.
- **Detection**: Follow each secret read to its fallback. Follow seed, migration and bootstrap code to principals a running deployment can authenticate.
- **Fix**: Require the value; create no default principal.

### T2.3 Failure Branch That Grants
- **Pattern**: The error, timeout, empty result or lost store behind a check yields "allowed": an exception swallowed around a permission check, a cache miss read as "no restriction", a policy service timeout that proceeds, an unreadable revocation list, a limiter whose store is down.
- **Detection**: For each decision, trace every non-success outcome of its inputs (exception, empty, timeout, partial read) to the result.
- **Fix**: Deny on failure; make a degraded mode explicit and bounded.

### T2.4 Setup Path Left Open
- **Pattern**: First-run, install, bootstrap, migration or recovery routes create the first administrator or reconfigure the system, and stay reachable after setup or re-open when state looks empty.
- **Detection**: Find what marks setup as complete, who can reset that mark, and whether the route checks it atomically with the action.
- **Fix**: A one-time token bound to the operator; disable the route after completion.

### T2.5 Interface That Is Easy to Misuse
- **Pattern**: The shortest call of a security interface is the unsafe one. The caller or the message selects the algorithm or mode; zero, empty, negative or null disables a limit or a lifetime; two parameters of the same type swap silently; verification succeeds with no key or no signature; unknown configuration keys and enum values are accepted without complaint.
- **Detection**: Read the interface as three callers: one in a hurry, one mistaken, one hostile. What does each obtain with the shortest call, a swapped argument, a zero? Then check the project's own call sites for that misuse.
- **Fix**: Safe default, distinct types, rejection of unknown and degenerate values.

### T2.6 Diagnostic Surface On by Default
- **Pattern**: Debug mode, introspection, sample applications and content, verbose errors, profiling or administration consoles are enabled unless turned off, and reachable in the deployed configuration.
- **Detection**: Resolve the deployed value and the route to the surface. A framework default applies when the configuration is silent and changes between versions: read the installed version's documented default.
- **Fix**: Off by default; removed at build time.

---

## Category T3: Abuse of Value

A legitimate actor obtains money, goods, credit or paid capacity the rules do not grant. CWE leads: 472, 602, 837, 841, 799.

### T3.1 Client-Stated Amount
- **Pattern**: A price, total, discount, quantity, currency, tax, plan or quota is taken from the request, or from a quote the client holds, at the moment value moves.
- **Detection**: At commit (charge, order, credit grant) find where each number comes from. Try negative and fractional quantities, a currency switch and a stale quote against the server's own catalogue and rules.
- **Fix**: Recompute at commit; client numbers are display only.

### T3.2 Benefit Taken More Than Once
- **Pattern**: A coupon, credit, trial, referral bonus, free tier, refund or gift is redeemed in parallel, replayed, or earned again by recycling an identity (a new account, an alias address, a member removed and added back).
- **Detection**: Name the uniqueness the rule needs (per account, per person, per payment instrument) and what enforces it under concurrency and across re-registration. Look for self-referral loops.
- **Fix**: An atomic conditional write on the uniqueness key.

### T3.3 Entitlement Read at the Wrong Place
- **Pattern**: A paid or plan-limited feature is gated on a client flag, a claim minted earlier, a cached plan, or in one route only; or the grant survives downgrade, cancellation, failed renewal or seat removal in a copy (token, cache, tenant flag, provisioned resource).
- **Detection**: At each gate find the source of the entitlement and its freshness. List every copy of the grant and what ends it.
- **Fix**: Read the current server-side entitlement at the gate; end the copies when it changes.

### T3.4 Payment Event Not Tied to the Order
- **Pattern**: Fulfilment follows a payment notification or return URL that is not compared with this order's amount, currency, customer and state; value is granted on a pending state; a refund, dispute or reversal does not take back what was granted.
- **Detection**: Compare the event's fields with the stored order. Walk the lifecycle in both directions: grant and reversal.
- **Fix**: Bind the event to the order; make every grant reversible by its opposite event.

### T3.5 Approval That Does Not Name What Runs
- **Pattern**: An approval, quote, confirmation or second-person sign-off is recorded for one operation, and execution reads values that changed afterwards (amount, recipient, items, script) or another object.
- **Detection**: Compare what is stored at approval with what is read at execution; look for edits allowed in between.
- **Fix**: Bind the approval to a digest of the operation; a change invalidates it.

### T3.6 The Operator's Resources Spent for the Caller
- **Pattern**: A feature spends the operator's money or reputation at the caller's choice: messages to recipients the caller names, invitations, model calls, storage, compute, with no per-actor limit, no consent of the recipient and no verification before the spend.
- **Detection**: Find endpoints that send or buy on request, above all before authentication. Who chooses the recipient and the size, and what bounds the total per actor and overall?
- **Fix**: Verify first, limit per actor, charge the actor.

### T3.7 Decision Verified Only by the Client
- **Pattern**: The client reports the outcome of a gate: a solved challenge, a risk or fraud decision, an age or eligibility check, a device attestation, a format check that decides a benefit.
- **Detection**: Does the server verify the result with its issuer, bound to this action, session and time, once? Compare what a format validator accepts with the population the benefit is meant for.
- **Fix**: Server-side verification bound to the action.

### T3.8 Harvest by a Legitimate Reader
- **Pattern**: A reader entitled to each record collects the whole set through export, large pages, sequential identifiers or an empty filter; the value lies in the aggregate.
- **Detection**: Look for aggregate bounds per actor and period on list, search and export.
- **Fix**: Aggregate limits and audit of bulk reads.

---

## Category T4: Check and Use Disagree

The check is correct for what it looked at; the consumer uses something else. CWE leads: 436, 180, 367, 347.

### T4.1 Inspector and Consumer Parse Differently
- **Pattern**: A filter, gateway, validator or scanner reads a request or document one way and the consumer another: duplicate keys or parameters, encodings, content type against body, multipart boundaries, nested formats, case. Content beyond the inspector's size limit passes uninspected.
- **Detection**: Name both parsers and compare them on the same edge input. Check what happens above the inspection limit: it must block.
- **Fix**: One parser whose result is passed on; reject ambiguous input.

### T4.2 Verified Object Is Not the Consumed Object
- **Pattern**: The signature, digest, scan or approval covers bytes or an element other than the one used afterwards: a re-serialized body, one element verified and identity read from another, an archive verified and a second download installed, a file checked and reopened by name.
- **Detection**: Trace the exact bytes or handle from verification to use.
- **Fix**: Use the verified bytes or the same handle.

### T4.3 Checked Form Is Not the Used Form
- **Pattern**: Validation runs before a transformation that changes meaning: decoding, normalization, case folding, joining, resolution, templating, markup that changes when parsed again after sanitization. A file's type is decided more than once by different rules (extension, content, declared type).
- **Detection**: Order the validate and transform steps. For one file list every type decision and which consumer relies on which.
- **Fix**: Canonicalize, then validate; one decision carried with the object.

### T4.4 Checked Destination Is Not the Connected Destination
- **Pattern**: A host is validated as text and resolved again at connect; a redirect is followed after validation; a stored callback destination is validated only at registration; credentials or internal headers travel across a redirect to another host; an address is classified by its string form.
- **Detection**: Follow the request from the check to the socket: resolutions, redirect policy, when a stored destination is validated again, which headers survive a change of host.
- **Fix**: Validate the resolved address at connect, for every hop and every delivery; drop credentials when the host changes.

### T4.5 Router and Handler Disagree
- **Pattern**: The layer that selects the route or decides "public" reads the request differently from the framework: path normalization (dot segments, encoded separators, trailing characters, case), method-override headers, request target against `Host`, media-type or version negotiation, prefix or suffix matching in a public-path list.
- **Detection**: Compare the matcher's string operations with the router's actual resolution; look for a request that matches the public list and routes to a protected handler.
- **Fix**: Decide on the route identity the router resolved.

---

## Category T5: Missing Binding

A proof is genuine and says nothing about this audience, operation, record or subject. CWE leads: 345, 294, 639, 295, 297.

### T5.1 Proof Without Audience, Sender or Operation
- **Pattern**: A token, assertion, challenge response, one-time code or presence result is valid somewhere it was not meant for: another service accepts the same bearer, a sender-constrained token is accepted without its proof, a challenge solved for one action serves another, a local presence check returns a boolean instead of releasing a key.
- **Detection**: List what the verifier compares (audience, client or key, action, session, nonce, time) and where else the same proof is accepted.
- **Fix**: Bind and verify each of them.

### T5.2 Ciphertext or Signature Without Its Context
- **Pattern**: An encrypted or authenticated value can be moved between records, tenants, fields or purposes: no associated data, one key for several purposes, the algorithm or its parameters read from the message, failures that differ by cause, compression before encryption next to attacker-chosen text.
- **Detection**: What does the value authenticate besides the payload? Would two stored values swapped still verify? Where is the algorithm chosen?
- **Fix**: Context as associated data, key separation, a fixed algorithm list, one failure.

### T5.3 Handle Without Its Principal
- **Pattern**: A pagination cursor, resume token, stream offset, export or job identifier, upload session, a reference nested in a payload, a "resolve any identifier" endpoint or a key built by concatenation is honoured for a caller other than the one it was issued to, or names another tenant's object.
- **Detection**: When each handle is redeemed, is the principal, tenant and filter checked again, or encoded and authenticated inside it? Look for ambiguous concatenation (`a|bc` against `ab|c`).
- **Fix**: Sign the handle with principal and query, or authorize again on use; structured keys.

### T5.4 Trust Attached to a Name
- **Pattern**: A tool, plugin, package, service binding, bucket, queue, hostname or registry entry is trusted for its name or description. Its definition can change after approval, or another party can claim the name.
- **Detection**: Compare what identifies the thing at approval with what identifies it at use (digest, key, authenticated owner). Who may register that name?
- **Fix**: Pin to a digest or identity; approve again on change.

### T5.5 Valid Claim About Another Subject
- **Pattern**: A federation token, attestation, provenance statement or certificate verifies, and the consumer does not compare the subject, repository, workflow, environment, host or audience it requires.
- **Detection**: List the claims compared after the signature check; check host verification in every client and every TLS stack the program uses.
- **Fix**: Compare each required claim; fail when one is absent.

---

## Category T6: Authority That Outlives Its Reason

The grant was right when given; the reason ended and a copy still works. CWE leads: 613, 672, 488, 459.

### T6.1 Copies of a Grant After Revoke
- **Pattern**: A role, membership, share, entitlement or consent is removed at its source while a copy still grants: token claims, sessions, caches, replicas, search indexes, pre-signed URLs, queued jobs, open streams, downstream systems.
- **Detection**: Enumerate the copies; for each, what ends it and how soon. A copy whose refresh fails must deny.
- **Fix**: Propagate revocation, or bound the life of the copy.

### T6.2 Reassigned Identifier, Released Name
- **Pattern**: Another party can obtain an identifier or name after its owner leaves: an email address, username, phone number, tenant slug, domain, bucket, package or namespace, a DNS record that points to a deprovisioned resource. Stored references, allowlists, federation or redirect trust still honour it.
- **Detection**: Find trust keyed on a recyclable name; follow deletion, rename and expiry; list the references that remain (DNS, CORS, redirect URIs, manifests).
- **Fix**: Key on an immutable identifier; tombstone released names; remove references on release.

### T6.3 Old Credential After Rotation
- **Pattern**: The previous password, key, token or recovery code works after a change; a rotation can be replayed; a verification result is cached beyond the credential's life; the path that sets a password and the path that verifies it transform it differently (normalization, truncation, hash parameters).
- **Detection**: After each change path, list what still authenticates. Compare cache lifetime with revocation, and the set transformation with the verify transformation.
- **Fix**: Invalidate at change; one canonical transformation.

### T6.4 State That Outlives Its Request
- **Pattern**: Module or global variables, memoized results, pools, warm workers, snapshots or coalesced in-flight fetches carry one caller's identity, tenant or data into the next request; a reused result is keyed without every input that changes it.
- **Detection**: Find state written during one request and read in another; check the reset on pool checkout; compare the key of each memo, cache or loader with the inputs that change the result (principal, tenant, locale, authorization).
- **Fix**: Request-scoped state, complete keys, reset on checkout.

### T6.5 Extension Grant Across Update and Removal
- **Pattern**: A plugin, integration, app or extension keeps tokens, permissions, hooks or scheduled work after it is disabled or removed; an update or downgrade widens what was approved or runs before approval is renewed.
- **Detection**: Follow install, update, downgrade, disable and removal: what is revoked at each, and whether a wider grant is shown and required.
- **Fix**: Revoke on removal; ask again for a wider grant.

### T6.6 Leftovers of a Failed or Cancelled Operation
- **Pattern**: Partial uploads, temporary files, exports, dumps, support bundles or queued messages stay readable, or are processed, after failure, cancellation or timeout.
- **Detection**: Follow error and cancel paths to cleanup; check the location and permissions of what remains and who can fetch it.
- **Fix**: Cleanup on every exit, private locations, expiry.

---

## Category T7: Authority From Position

The caller is believed because of where the request comes from or which component it passed. CWE leads: 290, 348, 441, 352.

### T7.1 Network Location as Authentication
- **Pattern**: Internal, same-host, loopback, private-range or cluster-local callers are treated as authenticated; a discovery service answers anyone on the local network; a loopback HTTP listener without a `Host` and `Origin` check is reachable from a web page.
- **Detection**: Find decisions on source address, interface or the absence of a proxy header. Who else can originate from that location: another tenant's workload, a server-side fetch, a page through DNS rebinding, another local user?
- **Fix**: Authenticate the peer; check `Host` and `Origin` on local listeners.

### T7.2 Value a Trusted Hop Sets
- **Pattern**: A header, claim, client address or identity field added by a gateway, edge or sidecar is trusted on a path that does not pass through it, or the client's own copy is not removed in every spelling. The origin is reachable around the edge; an asset or routing rule skips the function that checks.
- **Detection**: Name the component that sets each trusted value; enumerate the entries to its consumer; verify the stripping.
- **Fix**: Accept the value only over the authenticated hop; strip every variant at the first trusted hop.

### T7.3 Same-Site and Ambient Authority
- **Pattern**: Authority the browser attaches by itself (cookies, client certificates, HTTP authentication, network position) serves a request the user did not intend: a state change on a method the defence exempts, a token compared only with a cookie, content type as the only defence, a sibling subdomain treated as the same party, login and link-following routes before a session exists.
- **Detection**: For each state-changing route: the ambient credential, the defence, the position of the check relative to the effect, and which sibling origins can set cookies.
- **Fix**: A per-session token checked before effects, or a credential the browser does not attach.

### T7.4 Authority Handed to a Callee
- **Pattern**: A service calls another with its own broad identity instead of the caller's, forwards the caller's token to a party that should not hold it, or a callee trusts any holder of a service binding. Tenant context is dropped or taken from the caller across control-plane hops.
- **Detection**: For each hop: whose identity, which audience, and what the callee checks about the original principal and tenant.
- **Fix**: Propagate and verify the end-user and tenant context; audience-restricted tokens.

---

## Category T8: Agent Harness

Text from a workspace, a tool or a run takes the authority of the person or pipeline operating an agent. CWE leads: 1427, 829, 77, 150.

### T8.1 Approval Rule Matched on Text
- **Pattern**: Automatic approval is decided by a prefix, glob or regular expression over a command or tool-call string: a second command after a separator, a substitution, a redirection, an option that changes the meaning, a wrapper program, a path outside the intended tree. Wildcard grants and modes that skip approval are the limit case.
- **Detection**: Read the matcher, not the list of rules. Find an input the matcher accepts whose effect lies outside what the rule's author meant.
- **Fix**: Parse the command; match the resolved program and arguments; deny compound forms.

### T8.2 Configuration Supplied by the Workspace
- **Pattern**: The harness loads files from the repository or project with the operator's authority before trust is established: settings, hooks, tool or server lists, instruction files, environment files, task definitions. Opening the workspace is enough to run a command or change policy.
- **Detection**: List every file read from the workspace at start and what each can set (commands, servers, permissions, endpoints, environment). Does the trust question come before or after loading?
- **Fix**: Load workspace configuration only after explicit trust; never let it widen permissions silently.

### T8.3 Untrusted Text in an Automated Run
- **Pattern**: An agent in CI or a scheduled job receives issue, pull-request, comment, commit, branch, file or log text from someone without write access (directly, through an environment variable, or fetched by a tool at run time) while the job holds secrets or a write token; a later step evaluates the model's output as shell.
- **Detection**: Trigger, author of the text, path into the prompt, tools and permissions of the run, use of the output by later steps.
- **Fix**: No secrets and no write token on untrusted triggers; restricted tools; output handled as data.

### T8.4 Tool Definition That Changes After Approval
- **Pattern**: A tool or server description, schema or endpoint is fetched again at each start and trusted under the approval given to an earlier version; credentials for one server are sent to another that reuses its name.
- **Detection**: What is stored at approval (digest of the definition, server identity) and compared at use? What binds a credential to a server?
- **Fix**: Pin and approve again on change; bind credentials to the server's identity.

### T8.5 Policy That One Path Skips
- **Pattern**: A filter, redaction, permission or system policy applies on the main path and not on streaming, retry, the fallback model or provider, a sub-agent or a resumed session. Compaction or summarization of history drops the policy or the record of denials; an adapter turns tool or user text into system text.
- **Detection**: Enumerate the paths to the model and from the model to effects; compare what each applies; read what survives compaction.
- **Fix**: Enforce outside the model path, in one place.

### T8.6 Output Into a Terminal or Stored View
- **Pattern**: Model or tool output is written raw to a terminal (sequences that move the cursor, set the title, write the clipboard or hide text), to a transcript rendered later, or to a file another tool trusts.
- **Detection**: Find the sinks of raw output and what neutralizes control sequences; find who reads the stored copy.
- **Fix**: Strip or escape control sequences at the sink.

### T8.7 Hidden Channel in a File or Media
- **Pattern**: Text the operator does not see enters the instruction context: document metadata, comments, alternative text, hidden or tiny text, text recognized in images, transcripts, file names, tool results.
- **Detection**: Read the extraction pipeline; compare what is shown to the operator with what is sent to the model.
- **Fix**: Keep extracted text in data position with its provenance; show what is sent.

### T8.8 Context Sent Outward
- **Pattern**: Prompts, tool results, files or secrets of the workspace go to a provider, trace, telemetry or evaluation store beyond what the operator agreed; one tenant's context sits in a shared cache or log.
- **Detection**: List the outbound sinks, their retention and the redaction applied before sending.
- **Fix**: Minimize, redact, scope per tenant.

---

## Category T9: Containment of Untrusted Code

The program runs code it did not write and the boundary around that code has a hole. CWE leads: 693, 250, 653, 770.

### T9.1 Runs Without the Sandbox
- **Pattern**: The launcher starts the code when the sandbox, profile, namespace or policy fails to apply, is unsupported on the platform, or is disabled by a flag or variable the untrusted side can set; it falls back to direct execution.
- **Detection**: Follow each failure of sandbox setup to whether execution proceeds; read the platform branches and every opt-out switch with who controls it.
- **Fix**: Refuse to run.

### T9.2 Effective Capability Set
- **Pattern**: What the guest holds is the sum of its mounts, inherited descriptors and environment, tokens, sockets (container runtime, agent, display), devices, capabilities, writable host paths and reachable privileged services; one of them leads out.
- **Detection**: Enumerate the set from the launch arguments and configuration, not from the intent. Look for a writable mount of the guest's own policy or of files the host later executes, and for credentials in the environment.
- **Fix**: Minimal mounts, no ambient credentials, read-only where possible.

### T9.3 Egress
- **Pattern**: The guest reaches the host's loopback services, cloud metadata, the internal network or the whole internet where policy assumes it cannot; name resolution serves as a channel; enforcement covers one runtime or one address family; an approval for one host widens to others.
- **Detection**: Read the default route and policy of the guest on each runtime and for IPv4 and IPv6; read how an allowlist matches; look for a proxy the guest can bypass.
- **Fix**: Default deny, enforced at a layer the guest cannot change.

### T9.4 In-Language Sandbox
- **Pattern**: A restricted interpreter or expression evaluator exposes objects whose graph still reaches builtins, the loader, reflection, the filesystem or the process.
- **Detection**: From the objects handed to the guest, look for an attribute path to an unrestricted capability. A blocklist of names is not containment.
- **Fix**: Isolation by process or virtual machine; expose data only.

### T9.5 Host Interface of the Guest
- **Pattern**: The host offers functions, RPC or shared memory to the guest (plugin API, WebAssembly imports, tool API) and trusts their arguments: pointers, lengths, paths, handles; a host function performs a privileged action on the guest's word; a guest callback runs in the host.
- **Detection**: For each host function: the validation, the authority it exercises and how it knows which guest is calling.
- **Fix**: Validate on the host; capability handles; least authority per function.

### T9.6 Work Without a Meter, Teardown That Leaves
- **Pattern**: No bound holds on processor time, memory, wall time, processes, disk or output size; children survive the run; files, mounts, network state or credentials remain for the next run or the next guest.
- **Detection**: Check that limits are enforced by the host and not by the guest's cooperation; read what teardown removes on success, failure and kill; check whether a workspace is reused between guests.
- **Fix**: Host-enforced limits, the whole process tree killed, fresh state per guest.

---

## Routing

A lens role owns its category whole. A form found by another reviewer goes to the owner of the domain it appears in; one cause is reported once.

| Category | Lens role | Domain owners of single forms |
|---|---|---|
| T1 Control parity | `control-parity-auditor` | object and field grants: `authorization`; interceptors on RPC methods: `message-authority`; domain rules: `logic-integrity` |
| T2 Defaults and failure direction | `secure-default-auditor` | value an environment selects: `environment-binding`; flag transitions: `feature-flag`; literal secrets in source: `secret-exposure`; gates of deletions: `irreversible-action` |
| T3 Abuse of value | `value-abuse-auditor` | atomic counters: `transaction-integrity`; Stripe objects and events: `stripe`; admitted work: `capacity-quota`; provider bill: `runtime-cost` |
| T4 Check and use disagree | none | T4.1, T4.5: `http-framing`; T4.2: `callback-authenticity`, `message-authority`, `build-release`; T4.3: `input-validation`, `browser-security`; T4.4: `untrusted-resource` |
| T5 Missing binding | none | T5.1: `session-delegation`, `identity-transition`, `local-ipc`; T5.2: `secret-exposure`; T5.3: `authorization`, `message-authority`; T5.4, T5.5: `build-release`, `deployment-boundary`, `dependency-provenance` |
| T6 Authority that outlives its reason | none | T6.1: `session-delegation`, `cache-consistency`; T6.2, T6.3: `identity-transition`; T6.4: `http-framing`, `deployment-boundary`; T6.5: `build-release`, `local-ipc`; T6.6: `data-retention` |
| T7 Authority from position | none | T7.1: `deployment-boundary`, `local-ipc`; T7.2: `http-framing`, `deployment-boundary`; T7.3: `browser-security`; T7.4: `message-authority`, `deployment-boundary` |
| T8 Agent harness | `agent-harness-auditor` | an injected instruction reaching a tool effect: `ai-boundary`; CI triggers and secrets: `build-release`; markup rendering: `browser-security` |
| T9 Containment of untrusted code | `execution-containment-auditor` | deployment privileges of a workload: `deployment-boundary`; native memory at the host interface: `memory-safety` |

## Anti-Patterns for the Reviewer

- Do NOT report an absent control without the boundary it leaves open; an absent second layer where the first holds is not a finding.
- Do NOT treat a value only the operator sets (environment, command line, a file only the operator writes) as attacker input; show the lower-trust writer first.
- Do NOT report a missing check in client code when the server decides.
- Do NOT report a default, credential or switch that lives only in tests, fixtures, examples or documentation and never reaches a deployment.
- Do NOT report a weak primitive that protects nothing (a fast hash for a cache key); follow it to the decision it secures.
- Do NOT read a program that refuses to start on a missing setting as a defect of failure direction: that is the safe direction.
- Do NOT repeat a sink defect of `security.md` under a mechanism name; name the mechanism only when it explains why an existing control failed.
