# Security Vulnerabilities

Reference for defect taxonomy category 6.

---

## Category 6: Security Vulnerabilities

### 6.1 SQL Injection
- **CWE**: 89 | **OWASP**: A03:2021
- **Pattern**: User input concatenated into SQL string
- **Detection**: Taint analysis, regex for `execute(.*\+`, CodeQL `sql-injection`, Semgrep
- **Fix**: Parameterized queries / prepared statements, ORM query builders, stored procedures
- **Difficulty**: Low
- **Signature**: `"SELECT * FROM users WHERE id=" + userId`, `f"SELECT ... {input}"`

### 6.2 Cross-Site Scripting (XSS)
- **CWE**: 79 | **OWASP**: A03:2021
- **Types**:
  - Reflected -- input echoed in response
  - Stored -- persisted in DB, rendered to other users
  - DOM-based -- client-side JS writes to DOM
- **Detection**: Data flow to `innerHTML`, `dangerouslySetInnerHTML`, `document.write`, `|safe` (Django), `v-html` (Vue)
- **Fix**: Context-aware output encoding, CSP headers, React auto-escaping (avoid `dangerouslySetInnerHTML`)
- **Difficulty**: Medium
- **Signature**: `element.innerHTML = userInput`, `{{ data|safe }}`, `v-html="userContent"`

### 6.3 Command Injection
- **CWE**: 78 | **OWASP**: A03:2021
- **Pattern**: User input passed to shell commands
- **Detection**: Taint to `os.system()`, `shell=True`, `Runtime.exec()`, backticks, `child_process.exec`
- **Fix**: `subprocess.run([cmd, arg], shell=False)`, allowlists for commands, parameterized exec
- **Difficulty**: Low-Medium
- **Signature**: `os.system("ping " + host)`, `exec("ls " + dir)`

### 6.4 LDAP Injection
- **CWE**: 90
- **Pattern**: Special characters in LDAP queries (`*`, `(`, `)`, `\`, NUL)
- **Detection**: Taint analysis to LDAP search filters
- **Fix**: Escape per RFC 4515, parameterized LDAP queries, input validation
- **Difficulty**: Medium

### 6.5 Template Injection / SSTI
- **CWE**: 1336
- **Pattern**: User input used as template source, not template data
- **Detection**: `Template(user_input)`, `render_template_string(user_input)`, `eval` in template engines
- **Fix**: Never pass user input as template -- always as data/context, sandbox template engines
- **Difficulty**: Medium-High
- **Signature**: `Template(request.args['name']).render()`, Jinja2/Twig/Freemarker with user-controlled template

### 6.6 Authentication / Authorization Flaws
- **CWE**: 862 (missing authz), 863 (incorrect authz) | **OWASP**: A01:2021, A07:2021
- **Patterns**:
  - Missing auth middleware on routes
  - JWT `alg: none` accepted
  - IDOR -- direct object reference without ownership check
  - Privilege escalation -- user modifies role field
  - Session fixation -- session ID not rotated after login
  - Outbound login-per-request churn -- scheduled jobs/proxies submitting primary credentials per call while discarding reusable access/refresh tokens
  - Rotating refresh-token loss -- partial `200` omitting refresh token clobbers stored token to `null`, or unretried DB save burns a single-use rotated token
  - Multi-layer `401` origin confusion -- local proxy/BFF `401` mistaken for upstream expiry, forcing re-login of shared downstream credentials
- **Detection**: Route handlers without `@login_required`/`@PreAuthorize`, JWT library config audit, outbound auth-call frequency vs token TTL and refresh paths
- **Fix**: Framework-level auth enforcement, server-side JWT validation (reject `none`), RBAC/ABAC, ownership checks; cache/reuse outbound access tokens, preserve/persist rotating refresh tokens atomically with bounded write retry, distinguish proxy vs upstream `401`
- **Difficulty**: High
- **Signature**: `@GetMapping("/admin/users")` without `@PreAuthorize`, `/api/orders/{id}` without ownership check

### 6.7 Cryptographic Misuse
- **CWE**: 327 (broken algo), 330 (weak PRNG), 321 (hardcoded key) | **OWASP**: A02:2021
- **Weak algorithms**: MD5, SHA1 (for security), DES, 3DES, RC4, ECB mode, PKCS1v1.5
- **Weak PRNGs**: `Math.random()`, `random.random()`, `rand()`, `java.util.Random`
- **Construction**: no associated data binding a ciphertext or MAC to its record, tenant or purpose; one key for several purposes; algorithm or parameters read from the message; decryption failures that differ by cause
- **Truncation**: A password verifier or authentication cache key may ignore a suffix even when both paths transform the input identically. Some bcrypt APIs silently truncate after 72 bytes. Others reject longer inputs.
- **Detection**: Inspect weak constructors and hardcoded keys. For credentials compare encoded byte lengths after concatenation with the installed API's behavior on set, verify and cache lookup. Show which required input a successful decision ignores. Rejection before acceptance rules out silent truncation.
- **Fix**:
  - Encryption: AES-256-GCM, ChaCha20-Poly1305
  - Hashing: SHA-256+, BLAKE3
  - Passwords: Prefer Argon2id or scrypt. With legacy bcrypt enforce the byte limit consistently and plan migration for existing users. For authentication caches bind every required field unambiguously or revalidate on a hit.
  - PRNG: `SecureRandom`, `crypto.getRandomValues()`, `secrets` module
- **Difficulty**: Low
- **Signature**: `MessageDigest.getInstance("MD5")`, `new Random()` for tokens, `key = "hardcoded123"`

### 6.8 Insecure Deserialization
- **CWE**: 502 | **OWASP**: A08:2021
- **Pattern**: Deserializing untrusted data into arbitrary objects -- RCE risk
- **Dangerous APIs**:
  - Python: `pickle.loads()`, `yaml.load()` (without `SafeLoader`)
  - Java: `ObjectInputStream.readObject()`
  - Ruby: `Marshal.load()`
  - .NET: `BinaryFormatter.Deserialize()`
  - Model and data artifacts: pickle-based loaders (`torch.load`, `joblib.load`, `numpy.load(allow_pickle=True)`) on a file from an untrusted source; the safe default depends on the installed version
  - Signed serialized state (view state, session or flash cookies) under a default, published or leaked key
- **Fix**: Safe formats (JSON, Protobuf), `ObjectInputFilter` (Java 9+), `yaml.safe_load()`, type allowlists
- **Difficulty**: Low-Medium
- **Signature**: `pickle.loads(request.data)`, `new ObjectInputStream(untrustedStream)`

### 6.9 Path Traversal
- **CWE**: 22 | **OWASP**: A01:2021
- **Pattern**: `../` sequences in file paths allowing directory escape; an absolute, drive, UNC or device component that makes a path join discard its base
- **Detection**: Taint analysis to `open()`, `File()`, `fs.readFile()`, `Path.resolve()`
- **Fix**: `os.path.realpath()` then validate starts with base dir, `Path.normalize()`, reject `..` in input
- **Difficulty**: Low-Medium
- **Signature**: `open("/uploads/" + filename)` where filename = `../../etc/passwd`

### 6.10 Server-Side Request Forgery (SSRF)
- **CWE**: 918 | **OWASP**: A10:2021
- **Patterns**:
  - Fetching a URL from user input without allowlist (`requests.get(url)`, `axios.get()`, `HttpClient`, `fetch()` on server)
  - Following redirects to cloud metadata (`169.254.169.254`, `metadata.google.internal`, `fd00:ec2::254`)
  - DNS rebinding (resolve-check vs resolve-at-use race)
  - Blind SSRF via webhooks, PDF renderers, image proxies
  - Credentials or internal headers carried across a redirect to another host
  - A stored webhook or callback destination validated only when it is registered
- **Detection**: Taint from HTTP inputs into outbound HTTP calls; check redirect policies and scheme/host validation
- **Fix**: URL/host/scheme allowlist; disable redirects (`allow_redirects=False`) or validate each hop; block private/reserved/link-local IP ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `127.0.0.0/8`, `::1`); pin DNS resolution and revalidate on connect
- **Difficulty**: Medium-High
- **Signature**: `requests.get(user_url)`, accessing `http://169.254.169.254/latest/meta-data/`, webhook endpoints or renderers fetching arbitrary URLs

### 6.11 Timing Attacks
- **CWE**: 208
- **Pattern**: Non-constant-time comparison of secrets -- byte-by-byte timing leaks
- **Detection**: Code review for `==` on tokens/hashes/keys, timing analysis
- **Fix**:
  - Python: `hmac.compare_digest()`
  - Node.js: `crypto.timingSafeEqual()`
  - Java: `MessageDigest.isEqual()`
- **Difficulty**: High
- **Signature**: `if (token == storedToken)`, `password.equals(dbPassword)`

### 6.12 Secrets in Source Code
- **CWE**: 798 (hardcoded credentials), 259 (hardcoded password)
- **Detection regex patterns**:
  - AWS: `AKIA[0-9A-Z]{16}`
  - GitHub: `ghp_[a-zA-Z0-9]{36}`
  - OpenAI: `sk-[a-zA-Z0-9]{48}`
  - Private keys: `BEGIN.*PRIVATE KEY`
  - Generic: `(secret|key|password|token)\s*[:=]`
- **Tools**: TruffleHog, GitLeaks, git-secrets, pre-commit hooks
- **Fix**: Environment variables, vault systems (HashiCorp Vault, AWS Secrets Manager), `.gitignore` for `.env`
- **Difficulty**: Low-Medium
- **Signature**: `API_KEY = "sk-abc123..."`, `password = "admin123"` in config files

### 6.13 CORS Misconfiguration
- **CWE**: 942
- **Patterns**:
  - `Access-Control-Allow-Origin: *` with credentials
  - Reflecting `Origin` header without validation
  - Overly permissive allowed methods/headers
- **Detection**: Response header analysis, CORS config review
- **Fix**: Explicit origin allowlist, never reflect arbitrary origins with credentials, restrict methods
- **Difficulty**: Low-Medium

### 6.14 Missing Input Validation
- **CWE**: 20
- **Patterns**:
  - No server-side validation (relying on client only)
  - ReDoS from nested quantifiers `(a+)+$`
  - Missing length limits, type checks, range validation
- **Detection**: CodeQL, Semgrep rules, regex complexity analysis
- **Fix**: Server-side validation always, RE2 engine (no backtracking), Joi/Zod/Pydantic schemas, input length limits
- **Difficulty**: Medium-High
- **Signature**: `new RegExp(userPattern)`, no validation between HTTP handler and business logic

### 6.15 Regex Denial-of-Service (ReDoS)
- **CWE**: 1333 | **OWASP**: related to A04:2021 (Insecure Design)
- **Pattern**: Catastrophic-backtracking regex applied to attacker-controlled input. Nested quantifiers (`(a+)+`), overlapping alternations (`(a|a)*`), exponential blowup on unanchored patterns.
- **Detection**: Scan for regex literals with `+*` or `**`; Python `re.match` without `re.DOTALL`/`re.ASCII` flags on user input; `validators` / email-regex libraries older than a year; Semgrep rule `python.lang.security.audit.dangerous-regex`.
- **Fix**: Use `re2` (linear-time engine), `regex` library with timeout, rewrite pattern to eliminate nested quantifiers, validate length before matching, anchor patterns (`^...$`).
- **Difficulty**: Medium
- **Signature**: `re.match(r"^(a+)+$", user_input)`, `re.fullmatch(r"(\w+\s?)+", ...)`, unanchored email validators on untrusted input

### 6.16 Monetary Precision / Floating-Point Money (CWE-681 family)
- **CWE**: 681 (Incorrect Conversion between Numeric Types), 682 (Incorrect Calculation)
- **Pattern**: Financial calculations using IEEE-754 binary float (`float` in Python, `Number` in JS) instead of decimal / integer cents. Accumulated rounding errors, sum-not-equal-to-parts, fee miscalculations.
- **Detection**: Grep for `* 0.01`, `price: float`, `amount: Number`; check model schemas for `float`/`double` columns on money fields; scan for `round(...)` on totals (hides underlying drift).
- **Fix**: Use `decimal.Decimal` with explicit precision + rounding mode; store as integer minor units (cents / satoshi); use libraries like `moneyed` (Python) or `dinero.js` (TS); enforce via Pydantic `Decimal` / `condecimal`.
- **Difficulty**: Low to detect, medium to fix (schema migration)
- **Signature**: `total = sum(p * 0.01 for p in prices)`, `amount: float` in API payloads, SQLAlchemy `Float` column on a `price_usd` field

### 6.17 Injection Through Names, Options and Structure
- **CWE**: 88 (argument), 943 (query logic), 134 (format string), 470 (unsafe reflection), 93 / 113 (CRLF), 1236 (formula)
- **Patterns**:
  - Identifier position -- a sort column, field, table or operator taken from input; binding or escaping a value does not protect a name
  - Option position -- a value starting with `-` in an argument vector with no end-of-options marker
  - Operator objects -- a JSON object where a scalar was expected reaches a query builder, or a raw fragment is accepted
  - Text that is a program -- a format string, pattern, template or expression supplied as input
  - Names the runtime resolves -- a class, module, method or lookup name chosen by input
  - Record structure -- CR/LF or separators written into mail or HTTP headers and line protocols
  - Formula cells -- exported values beginning with `=`, `+`, `-` or `@` opened by a spreadsheet
- **Detection**: For each sink ask which positions take a name, an option or structure instead of a value, and trace input to those positions
- **Fix**: Allowlist of names; `--` before positional arguments; scalar type checks before the query builder; constant formats and templates; encode or reject separators; neutralize formula prefixes
- **Difficulty**: Medium
- **Signature**: `ORDER BY ${sort}`, `["git", "log", rev]` with `rev = "--output=..."`, `User.find({name: req.body.name})`, `getattr(module, name)()`

### 6.18 XML External Entities and Resources
- **CWE**: 611, 776
- **Pattern**: An XML parser resolves external entities, DTDs, XInclude or stylesheets from an untrusted document -- file disclosure, server-side requests, entity expansion
- **Detection**: Parser construction and feature flags for every XML, SVG, office-document and SOAP input; the default differs by library and version
- **Fix**: Disable DTDs and external resolution, use a hardened parser (`defusedxml`), limit expansion
- **Difficulty**: Low-Medium
- **Signature**: `XMLParser(resolve_entities=True)`, `DocumentBuilderFactory` without `disallow-doctype-decl`

### 6.19 Mass Assignment and Over-Broad Serialization
- **CWE**: 915, 213
- **Patterns**:
  - Request body bound wholesale to a model or update call -- the caller sets fields the form never showed (role, owner, price, verified)
  - Response built from the whole object -- fields the reader may not see leave the server or are hidden only by the client; a field-selection parameter reaches unlisted properties
- **Detection**: Compare the fields a write accepts and a read returns with the list allowed for that role and operation
- **Fix**: Explicit allowlist per operation and role, for writes and for reads
- **Difficulty**: Low-Medium
- **Signature**: `User.update(req.body)`, `Model(**payload)`, `fields = "__all__"`, `res.json(user)`

### 6.20 Asymmetric Work and Amplification
- **CWE**: 405, 400, 409, 770
- **Patterns**:
  - Cheap request, expensive work -- before authentication or a limit, per frame on a long-lived connection, on input rejected afterwards
  - Expanded execution -- nested or aliased queries, batches, decompression, recursive documents
  - Amplification toward a third party -- a small request causes a large response or a fan-out to an address the caller names
  - Spend -- each request buys a paid call, message or storage
  - Control skipped under load -- a limiter or verification bypassed when its store or dependency is slow
  - Multiplied recovery -- retries at several layers, fallbacks and restart loops that multiply one failure
- **Detection**: Compare server and caller cost per request and connection. Check limits on expanded size and depth. For GraphQL aliases and batches verify that the account's quota counts each authentication attempt, even under concurrency.
- **Fix**: Bound the expanded work; authenticate and admit before expensive work; budget per actor; one owner of retries
- **Difficulty**: Medium
- **Signature**: unbounded query depth or aliases, a compressed-size limit only, a verification message endpoint with no limit per recipient

### 6.21 Exposure Through Build and Diagnostic Artifacts
- **CWE**: 540, 215, 209, 532
- **Patterns**:
  - Source maps, build metadata, comments and unused code in a public bundle
  - Stack traces, queries and internal paths in responses; crash dumps and support bundles holding memory, environment or other tenants' data
  - Analytics, session replay and tracing that capture form fields, tokens or request bodies and send them to a third party
  - File metadata (location, author, software, original name) left in files served to others
- **Detection**: Read the release build configuration and the published artifact; list third-party scripts and what they capture; follow dumps and bundles to their readers
- **Fix**: Strip at build; mask fields before capture; private dumps with expiry; remove metadata on upload
- **Difficulty**: Low-Medium
- **Signature**: `*.js.map` beside a production bundle, a replay script without masking on a payment form

---

## Quick Reference: Security Detection Priorities

| Priority | Vulnerability | CWE | Automated Detection Feasibility |
|----------|--------------|-----|-------------------------------|
| Critical | SQL Injection | 89 | High -- taint analysis |
| Critical | Command Injection | 78 | High -- taint analysis |
| Critical | Deserialization | 502 | High -- API pattern matching |
| High | XSS | 79 | Medium -- data flow analysis |
| High | Auth flaws | 862/863 | Medium -- route analysis |
| High | Path Traversal | 22 | High -- taint analysis |
| High | Secrets in code | 798 | High -- regex patterns |
| High | Injection through names, options and structure | 88 / 943 / 134 | Medium -- sink position analysis |
| High | XML external entities | 611 | High -- parser configuration |
| High | Mass assignment and over-broad serialization | 915 / 213 | Medium -- field list comparison |
| Medium | SSRF | 918 | Medium -- taint analysis, allowlist check |
| Medium | Template Injection | 1336 | Medium -- API pattern matching |
| Medium | ReDoS | 1333 | Medium -- regex AST analysis, quantifier heuristics |
| Medium | Monetary Precision | 681 / 682 | High -- schema scan for `float` on money fields |
| Medium | Asymmetric work and amplification | 405 / 770 | Low -- requires cost reasoning |
| Medium | Exposure through build and diagnostic artifacts | 540 / 215 | High -- artifact inspection |
| Lower | Timing attacks | 208 | Low -- requires context understanding |
