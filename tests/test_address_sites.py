"""A string is evidence of a candidate location, even when no service names it."""
import json
import os
import re
import time
from functools import reduce
from pathlib import Path

from daodan.core import file_inventory, pipeline, premap, snapshot
from test_codebase_map_container_runner import manifest_of


def discover(manifest, events=None):
    results = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True,
                           listeners=[events.append] if events is not None else [])
    result = results["find_entry_points"]
    assert "address_sites" in result
    from daodan.core import address_sites

    record = address_sites.for_inventory(manifest, premap.current(manifest)["binding"]["inventory_digest"])
    assert result["address_sites"] == {"count": len(record["sites"]), "gaps": len(record["gaps"])}
    return record


def test_fast_scan_preserves_unknown_sites_and_holes_without_running_the_project(tmp_path):
    project, manifest = manifest_of(tmp_path, {"pay.py": """
from pathlib import Path
Path(__file__).with_suffix('.ran').touch()
# 'https://comment.invalid'
tenant = 'shop'
def pay():
    return f"https://{tenant}.example.org/{order.id}"
def refund():
    return "https://api.stripe.com", "https://api.stripe.com"
"""})
    premap.write(manifest)
    record = discover(manifest)
    assert not (project / "pay.ran").exists()
    assert not record["gaps"]
    pay, refund = record["sites"]
    assert (pay["file"], pay["line"], pay["function"], pay["pattern"]) == (
        "pay.py", 7, "pay.py::pay", "https://${}.example.org/${}")
    assert pay["parts"][0] == [{"name": "tenant", "file": "pay.py", "line": 5}]
    assert pay["parts"][1][0]["name"] == "order"
    assert (refund["line"], refund["function"], refund["pattern"], refund["parts"]) == (
        9, "pay.py::refund", "https://api.stripe.com", [])
    assert discover(manifest) == record


def test_each_strings_grammar_reports_the_literal_only_once(tmp_path):
    fixtures = json.loads(Path(__file__).with_name("fixtures").joinpath("host-literals.json").read_bytes())
    files = {f"client.{ext}": fixtures[f"client.{ext}"] for ext in "py js ts tsx cs go java kt rs".split()}
    files.update({f"client.{ext}": 'const char *url = "https://api.telegram.org/";' for ext in ("c", "cpp")})
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    record = discover(manifest)
    assert {s["file"] for s in record["sites"]} == set(files)
    assert len(record["sites"]) == len(files)
    assert all(s["pattern"].startswith("https://api.telegram.org/") for s in record["sites"])


def test_only_fixed_text_counts_and_sensitive_url_parts_stay_private(tmp_path):
    _, manifest = manifest_of(tmp_path, {"store.ts": """
const nested = `prefix ${"https://inside.example.org/"}`;
const ignored = `x${a /* https://comment.invalid */}`;
const url = `https://${tenant}.example.org/${item}`;
const login = "https://user:canary@example.org/buy?canary#canary";
const no = "/orders";
"""})
    premap.write(manifest)
    record = discover(manifest)
    assert "canary" not in json.dumps(record)
    inner, url, login = record["sites"]
    assert inner["pattern"] == "https://inside.example.org/"
    assert url["pattern"] == "https://${}.example.org/${}"
    assert [part[0]["name"] for part in url["parts"]] == ["tenant", "item"]
    assert login["line"] == 5


def test_pattern_retains_only_the_parts_of_the_public_address(tmp_path):
    _, manifest = manifest_of(tmp_path, {"shop.js": """
const url = `https://${user}@${domain}/order/${id}?secret=${key}#${part}`;
const base = "custom://";
"""})
    premap.write(manifest)
    url, base = discover(manifest)["sites"]
    assert url["pattern"] == "https://${}/order/${}"
    assert [part[0]["name"] for part in url["parts"]] == ["domain", "id"]
    assert base["pattern"] == "custom://"


def test_short_credentials_are_withheld_even_when_a_driver_writes_them_in_the_path(tmp_path):
    from daodan.core import flows

    _, manifest = manifest_of(tmp_path, {"shop.js": """
const db = "jdbc:sqlserver://db;password=q7;";
const computed = "jdbc:hive2://db.example.org:10000/shop;user=ann;password=" + key;
"""})
    premap.write(manifest)
    record = discover(manifest)
    assert "password=q7" not in json.dumps(record)
    assert [s["pattern"] for s in record["sites"]] == [None, "hive2://db.example.org:10000/shop;user=ann;password="]
    assert [row["host"] for row in flows.cached_links(manifest, [])["addresses"]] == [None, "db.example.org"]


def test_the_text_around_an_address_does_not_hide_its_host(tmp_path):
    from daodan.core import flows

    _, manifest = manifest_of(tmp_path, {"shop.py": r"""
host = "pay.example.org"
HELP = "Need help? Read https://docs.example.org/start. Or ask @shop #orders"
CART = "https://cdn.example.org/npm/cart@2.1/cart.js"
NOTE = 'See <https://notes.example.org> or "https://quote.example.org"'
LINE = f"GET https://{host}/orders?id=1 HTTP/1.1"
POLICY = f"img-src https://img.example.org; script-src https://{other}/a https://{host}/a"
LOG = "\nhttps://log.example.org\n"
DATABASE = "jdbc:postgresql://db.example.org:5432/shop"
RULE = r"https://github\.com/shop"
AGENT = "shop/1.0 (+https://shop.example.org)"
ORIGINS = "https://one.example.org,https://two.example.org:8443/a,b;nats://three.example.org|http://four.example.org"
QUOTED = "'https://five.example.org','https://six.example.org/x'"
CLONE = "git clone https://shop:<token>@git.example.org/shop.git"
BUCKET = "https://s3.<region>.example.org/bills"
PAGE = "Read https://seven.example.org<br>Or ask me@example.org"
DEEP = "Open my_shop://callback"
PRINTED = "%s://%s/orders"
LINK = "[https://eight.example.org](https://nine.example.org)"
GUIDE = "https://api.<your-domain>, https://shop-<hash>-<team>.example.app/x or https://ten.example.org.<BR> Then"
SLANTED = "_https://shop.example.org_"
CUT = "https://shop-" + region + ".example.org"
TAGS = "<li>https://one.example.org<li>https://two.example.org/a<td>ann@mail.example.net https://three.example.org<b> or"
ENDS = "Read https://three.example.org.<b>Note</b>"
LINES = "Base https://four.example.org<br>/orders, https://five.example.org.<p> or https://six.example.org.<LI>"
MAIL = "Web: https://shop.example.org<br>" + "ann@example.org<br>"
"""})
    premap.write(manifest)
    sites = discover(manifest)["sites"]
    assert [(s["line"], s["pattern"]) for s in sites] == [
        (3, "https://docs.example.org/start"),
        (4, "https://cdn.example.org/npm/cart@2.1/cart.js"),
        (5, "https://notes.example.org"), (5, "https://quote.example.org"),
        (6, "https://${}/orders"),
        (7, "https://img.example.org"), (7, "https://${}/a"), (7, "https://${}/a"),
        (8, "https://log.example.org"),
        (9, "postgresql://db.example.org:5432/shop"),
        (10, r"https://github\.com/shop"),
        (11, "https://shop.example.org"),
        (12, "https://one.example.org"), (12, "https://two.example.org:8443/a,b"), (12, "nats://three.example.org"),
        (12, "http://four.example.org"),
        (13, "https://five.example.org"), (13, "https://six.example.org/x"),
        (14, "https://git.example.org/shop.git"), (15, "https://s3.<region>.example.org/bills"),
        (16, "https://seven.example.org"), (17, "my_shop://callback"), (18, "%s://%s/orders"),
        (19, "https://eight.example.org"), (19, "https://nine.example.org"),
        (20, "https://api.<your-domain>"), (20, "https://shop-<hash>-<team>.example.app/x"), (20, "https://ten.example.org"),
        (21, "https://shop.example.org_"), (22, "https://shop-"),
        (23, "https://one.example.org"), (23, "https://two.example.org/a"), (23, "https://three.example.org"),
        (24, "https://three.example.org"), (25, "https://four.example.org"), (25, "https://five.example.org"),
        (25, "https://six.example.org"), (26, "https://shop.example.org")]
    rows = flows.cached_links(manifest, [])["addresses"]
    assert [row["host"] for row in rows] == [
        "docs.example.org", "cdn.example.org", "notes.example.org", "quote.example.org", "pay.example.org",
        "img.example.org", None, "pay.example.org", "log.example.org", "db.example.org", None, "shop.example.org",
        "one.example.org", "two.example.org", "three.example.org", "four.example.org", "five.example.org",
        "six.example.org", "git.example.org", None, "seven.example.org", None, None, "eight.example.org",
        "nine.example.org", None, "ten.example.org", None, None,
        "one.example.org", "two.example.org", "three.example.org", "three.example.org", "four.example.org",
        "five.example.org", "six.example.org", "shop.example.org"]
    assert [row["grade"] for row in rows if row["line"] == 7] == ["mentioned", "unresolved", "inferred"]


# A string that a variable receives, in every grammar of the reader.
RECEIVES = {
    "py": "url = {}", "js": "const url = {};", "ts": "const url = {};", "tsx": "const url = {};", "rb": "url = {}",
    "ex": "url = {}", "java": "class Shop {{ String url = {}; }}", "cs": "class Shop {{ string url = {}; }}",
    "go": "package shop\nvar url = {}", "kt": "val url = {}", "rs": "fn shop() {{ let url = {}; }}", "c": "char *url = {};",
    "cpp": "auto url = {};", "dart": "var url = {};", "php": "<?php $url = {};", "swift": "let url = {}"}


def test_an_escape_after_an_address_does_not_hide_its_host_in_any_grammar(tmp_path):
    text = r'"GET https://shop.example.org\n"'
    files = {f"shop.{ext}": source.format(text) for ext, source in RECEIVES.items()}
    files["terminal.js"] = r'const link = "\u001b]8;;https://shop.example.org\u0007";'
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    assert {s["file"]: s["pattern"] for s in discover(manifest)["sites"]} == dict.fromkeys(files, "https://shop.example.org")


def test_the_time_to_read_grows_with_the_length_of_a_text_and_of_a_list():
    from daodan.core import entries
    from daodan.core.address_sites import HOLE, _strings, addresses

    start = time.monotonic()
    found = list(addresses(HOLE + " http://shop.example/${}" * 40_000, [*range(40_001)]))
    assert len(found) == 40_000 and found[-1][:2] == ("http://shop.example/${}", [40_000])
    assert len(list(addresses("a" * 80_000 + " https://shop.example.org", []))) == 1
    for grammar, source, count in (
            ("javascript", b"const scopes = [" + b'"https://shop.example.org", "@shop/cart", ' * 8_000 + b"];", 8_000),
            ("elixir", b'url = "https://shop"' + b' <> key("a")' * 3_000, 1),
            ("javascript", b'const page = "https://shop' + b".<b>" * 24 + rb'.\n" + "@shop";', 1)):
        root = entries._parse(source, grammar)
        assert len(list(_strings(grammar, entries._query(grammar, "strings"), root, source))) == count
    assert time.monotonic() - start < 10  # under a second here, and minutes when each one looks at all the others


def test_pages_of_one_host_in_a_text_give_one_link(tmp_path):
    from daodan.core import flows

    _, manifest = manifest_of(tmp_path, {"shop.py": """
def ask():
    return "https://docs.example.org/a https://docs.example.org/b https://shop.example.org", "https://docs.example.org"
"""})
    premap.write(manifest)
    assert len(discover(manifest)["sites"]) == 4
    rows = flows.cached_links(manifest, [])["addresses"]
    assert [(row["column"], row["host"]) for row in rows] == [
        (11, "docs.example.org"), (11, "shop.example.org"), (93, "docs.example.org")]


def test_a_password_cut_from_its_host_is_withheld(tmp_path):
    _, manifest = manifest_of(tmp_path, {
        "split.py": """
joined = "postgresql://admin:canary" + "@db.example.org/shop"
beside = "postgresql://admin:canary" "@db.example.org/shop"
slash = "postgresql://admin:7/canary@db.example.org/shop"
mark = "redis://admin:7?canary@db.example.org/0"
hash = "https://admin:7#canary@db.example.org/shop"
blank = "postgresql://admin:canary word@db.example.org/shop"
digits = "postgresql://admin:123456" + "@db.example.org/shop"
mail = "smtp://shop@example.org:canary" + "@mail.example.org:587"
""",
        "split.js": "const url = `https://admin:canary${end}`;",
        "Shop.java": 'class Shop { String url = "smtp://shop@example.org:canary" + end; }',
        "ports.go": """package shop
var local = "http://localhost:8080/pay"
var six = "http://[::1]:8080/pay"
var printed = "http://%s:%d/pay"
var named = "http://127.0.0.1:{port}/pay"
var any = "http://localhost:*"
var blank = "http://localhost:<port>/pay"
var both = "mongodb://db1.example.org:27017,db2.example.org:27017/shop"
""",
        "ports.kt": """
val plain = "http://localhost:$port/pay"
val dotted = "http://localhost:${config.port}/pay"
val spring = "http://localhost:\\${server.port:8080}/pay"
""",
        "Ports.java": 'class Ports { String url = "http://localhost:${server.port}/pay"; }',
    })
    premap.write(manifest)
    record = discover(manifest)
    assert not {"canary", "123456"} & set(re.findall(r"\w+", json.dumps(record)))
    # The `@` that a string begins with says what the string before it ends with: only the scheme is left of that one.
    assert [s["pattern"] for s in record["sites"] if "orts" not in s["file"]] == [
        None, None, "postgresql://", "postgresql://", None, None, None, None, "postgresql://", "smtp://"]
    assert [s["pattern"] for s in record["sites"] if "orts" in s["file"]] == [
        "http://localhost:${server.port}/pay",
        "http://localhost:8080/pay", "http://[::1]:8080/pay", "http://%s:%d/pay", "http://127.0.0.1:{port}/pay",
        "http://localhost:*", "http://localhost", "mongodb://db1.example.org:27017,db2.example.org:27017/shop",
        "http://localhost:$${}/pay", "http://localhost:${${}}/pay", r"http://localhost:\${server.port:8080}/pay"]


def test_an_at_sign_in_the_strings_joined_after_an_address_marks_it_as_private(tmp_path):
    from daodan.core import flows

    joins = [("py", "{} + {}"), ("py", "{} {}"), ("py", "({}  # the host\n {})"), ("js", "{} + // the host\n {}"),
             ("ts", "{} + {}"), ("tsx", "{} + {}"), ("java", "{} + {}"), ("cs", "{} + {}"), ("go", "{} + {}"),
             ("kt", "{} + {}"), ("rs", "{}.to_string() + {}"), ("c", "{} {}"), ("cpp", "{} {}"), ("dart", "{} + {}"),
             ("rb", "{} + {}"), ("rb", "{} {}"), ("ex", "{} <> {}"), ("php", "{} . {}"), ("swift", "{} + {}"),
             # A string between the two belongs to the address, unless a call or an index receives it.
             ("py", '{} + ":" + {}'), ("py", '{} + os.environ["KEY/a"] + {}'), ("py", '{} + (key or "a/b") + ({} + path)'),
             ("js", '{} + process.env["KEY/a"] + ({})'), ("ts", '{} + key("KEY/a") + `${{path}}` + {}'),
             ("tsx", '{} + key("KEY/a") + {}'), ("java", '{} + System.getenv("KEY/a") + ({})'),
             ("cs", '{} + keys["KEY/a"] + ({})'), ("go", '{} + os.Getenv("KEY/a") + ({})'),
             ("kt", '{} + System.getenv("KEY/a")!! + ({})'), ("rs", '{}.to_owned() + &key("KEY/a") + {}'),
             ("c", "{} KEY {}"), ("cpp", 'std::string({}) + key("KEY/a") + {}'), ("dart", '{} + keys["KEY/a"]! + ({})'),
             ("rb", '{} + ENV.fetch("KEY/a") + ({})'), ("ex", '{} <> (key("KEY/a") <> {})'),
             ("php", '{} . getenv("KEY/a") . ({})'), ("swift", '{} + keys["KEY/a"]! + ({})')]
    # Each of these reads as a host by itself.
    cut = ["postgresql://admin:12345", "https://canary", "jdbc:mysql://admin:P@canary", "redis://admin:7/canary"]
    files = {f"{i}-{j}.{ext}": RECEIVES[ext].format(form.format(f'"{address}"', '"@db.example.org/shop"'))
             for i, (ext, form) in enumerate(joins) for j, address in enumerate(cut)}
    # The user name goes on in the next string, or a password is computed in one of the two.
    files |= {"token.py": 'url = "https://canary" + ":x-oauth-basic@git.example.org/shop.git"',
              "key.py": """url = "https://canary:" + f"{keys['git/a']}@git.example.org" """,
              "token.js": 'const url = `https://canary:${keys["git"]}` + "@git.example.org";',
              "part.py": 'url = "https://canary:<token>" + "@git.example.org"',
              "many.py": 'url = "https://canary"' + r' + key("\\")' * 19 + ' + "@git.example.org"'}
    # An `@` that no user name comes before: in a list, a path, a query, a comparison, a call and another text.
    kept = """
scopes = ["https://registry.example.org", "@shop/cart"]
package = "https://cdn.example.org/npm/cart" + "@2.1/cart.js"
image = "https://cdn.example.org/npm/" + name + "@2x.png"
base = "https://api.example.org"
mail = name + "@example.org"
page = "https://docs.example.org" + "/start@2"
find = "https://find.example.org" + "?mail=ann@example.org"
part = "https://part.example.org" + "#ann@example.org"
text = "https://text.example.org" + " @shop" + "https://line.example.org" + "\\n@shop"
marks = '"https://quote.example.org' + '"@shop' + "<https://angle.example.org" + ">@shop" + "`https://tick.example.org" + "`@shop"
call = "https://call.example.org" + path("@shop") + "/a"
send("https://send.example.org", "@shop")
"""
    files |= {"kept.py": kept, "kept.js": 'const known = url === "https://shop.example.org" || name === "@shop";'}
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    record = discover(manifest)
    assert {s["file"] for s in record["sites"]} == set(files)
    assert not {"canary", "admin", "12345"} & set(re.findall(r"\w+", json.dumps(record["sites"])))
    # The pattern is the text of its own string, without the `@` of the next.
    assert [s["pattern"] for s in record["sites"] if s["file"] == "kept.py"] == [
        "https://registry.example.org", "https://cdn.example.org/npm/cart", "https://cdn.example.org/npm/",
        "https://api.example.org", "https://docs.example.org", "https://find.example.org", "https://part.example.org",
        "https://text.example.org", "https://line.example.org", "https://quote.example.org", "https://angle.example.org",
        "https://tick.example.org", "https://call.example.org", "https://send.example.org"]
    rows = flows.cached_links(manifest, [])["addresses"]
    assert [row["host"] for row in rows if row["host"]] == [
        "shop.example.org", "registry.example.org", "cdn.example.org", "cdn.example.org",
        *(f"{name}.example.org" for name in "api docs find part text line quote angle tick call send".split())]


def test_a_line_of_its_own_after_an_address_does_not_hide_its_host_in_any_grammar(tmp_path):
    joins = {**dict.fromkeys(RECEIVES, "{} + {}"), "ex": "{} <> {}", "php": "{} . {}", "c": "{} {}", "cpp": "{} {}"}
    lines = [(r'"SHOP_URL=https://shop.example.org\n"', '"SHOP_MAIL=ann@example.org"'),
             ('"https://shop.example.org"', r'"\nann@example.org"'), ('"https://shop.example.org"', r'"\n"', '"ann@example.org"')]
    files = {f"{i}.{ext}": RECEIVES[ext].format(reduce(join.format, strings))
             for ext, join in joins.items() for i, strings in enumerate(lines)}
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    assert {s["file"]: s["pattern"] for s in discover(manifest)["sites"]} == dict.fromkeys(files, "https://shop.example.org")


def test_a_password_after_another_address_stays_private(tmp_path):
    from daodan.core import flows

    _, manifest = manifest_of(tmp_path, {"shop.py": """
caches = "redis://cache.example.org/0;redis://:canary@backup.example.org/0"
queues = "https://shop.example.org/a,nats://shop:canary@queue.example.org"
proxy = "https://proxy.example.org/to/redis://:canary@inner.example.org/0"
package = "https://cdn.example.org/npm:cart@2.1/cart.js"
"""})
    premap.write(manifest)
    record = discover(manifest)
    assert "canary" not in json.dumps(record)
    assert [s["pattern"] for s in record["sites"]] == [
        "redis://cache.example.org/0", "redis://backup.example.org/0",
        "https://shop.example.org/a", "nats://queue.example.org", None, "https://cdn.example.org/npm:cart@2.1/cart.js"]
    assert [row["host"] for row in flows.cached_links(manifest, [])["addresses"]] == [
        "cache.example.org", "backup.example.org", "shop.example.org", "queue.example.org", None, "cdn.example.org"]


def test_an_address_after_the_name_of_a_credential_is_withheld(tmp_path):
    secret = "https://hooks.example.org/canary"
    _, manifest = manifest_of(tmp_path, {
        "secret.py": "\n".join(f"text = {text!r}" for text in (
            f"WEBHOOK_SECRET={secret}", f"run --token={secret}", f"webhook.secret = '{secret}'", f"hooks[secret]={secret}",
            f"WEBHOOK_SECRET=[slack:{secret}]", f"STORAGE_KEY=BlobEndpoint={secret}", f"SHOP_DSN=jdbc:{secret}",
            f"WEBHOOK_SECRET={secret},{secret}?a=1&b=2;{secret}", f"SHOP_URL=https://shop.example.org/a;API_TOKEN = {secret}",
            f"webhook_secret =\n    {secret}", f"SHOP_URL=x\r\nWEBHOOK_SECRET=\r\n\t'{secret}'",
            f"webhook_secret\n  = {secret}")) + f"""
page = '''
const webhookSecret =
  "{secret}";
'''
quoted = "webhook_secret =\\n  \\"{secret}\\""
""",
        "shown.py": r"""
port = "port=1 SHOP_URL=https://shop.example.org/orders"
lines = "API_KEY=x\nSHOP_URL=https://shop.example.org/orders"
page = '''API_KEY=x
SHOP_URL=https://shop.example.org/orders'''
below = "API_KEY=x\nhttps://shop.example.org/orders"
empty = "API_KEY=\nSHOP_URL=https://shop.example.org/orders"
note = "API_KEY=\n# https://shop.example.org/orders"
letter = "API_KEY=n\nhttps://shop.example.org/orders"
listed = "https://shop.example.org/orders?token=\nhttps://shop.example.org/orders"
query = "https://shop.example.org/orders?token=canary"
"""})
    premap.write(manifest)
    record = discover(manifest)
    assert "canary" not in json.dumps(record)
    assert [s["pattern"] for s in record["sites"] if s["file"] == "secret.py"] == [None] * 9 + [
        "https://shop.example.org/a;API_TOKEN", *[None] * 6]
    assert [s["pattern"] for s in record["sites"] if s["file"] == "shown.py"] == ["https://shop.example.org/orders"] * 10


def test_a_secret_in_these_forms_of_an_address_is_a_known_gap(tmp_path):
    """The forms of the row in `docs/architecture/services/secrets-and-masking.md`: one that is withheld leaves both."""
    first, at = '"https://canary"', '"@git.example.org"'
    files = {f"{i}.{ext}": source for i, (ext, source) in enumerate((
        # Another way to join the strings, or a call that holds the second.
        ("py", f'url = "".join([{first}, {at}])'), ("py", f"url = {first} + ({at} if on else path)"),
        ("py", f"url = {first} + str({at})"), ("py", f'url = "https://canary%s" % {at}'),
        ("rs", f"fn a() {{ let url = concat!({first}, {at}); }}"), ("js", f"let url = {first}; url += {at};"),
        ("cpp", f"void a() {{ out << {first} << {at}; }}"),
        # The `@` is a character, an escape or in a string of another form.
        ("java", f"class A {{ String url = {first} + '@' + host; }}"), ("py", rf'url = {first} + "\x40git.example.org"'),
        ("rb", f"url = {first} + <<~HOST\n  @git.example.org\nHOST\n"), ("cs", f"class A {{ string url = {first} + @{at}; }}"),
        # Something else comes before it.
        *(("py", f"url = {first} + '{before}@git.example.org'") for before in (*'/?# "`<', r"\n")),
        ("py", f"url = {first} + '\\\"@git.example.org'"), ("py", f"url = {first}" + ' + key("a")' * 20 + f" + {at}"),
        ("py", f'url = "redis://canary:12345" + str({at})'),
        # It reads as a part of the path, or nothing marks the value.
        ("py", 'url = "oracle://shop.admin/canary@db.example.org"'),
        ("py", 'url = "https://proxy.example.org/admin:canary@db.example.org"'),
        ("py", """text = "url = 'https://canary' + '@git.example.org'" """),
        ("py", 'text = "BlobEndpoint=https://shop.blob.core.windows.net/;SharedAccessSignature=canary"'),
        ("py", 'text = "token: https://hooks.example.org/canary"'),
        ("py", "text = 'webhook_secret = [\\n  https://hooks.example.org/canary'"),
        ("py", "text = 'WEBHOOK_SECRET=https://hooks.example.org/a,\\n  https://hooks.example.org/canary'")))}
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    assert {s["file"] for s in discover(manifest)["sites"] if "canary" in (s["pattern"] or "")} == {*files}


def test_a_failed_secret_check_is_a_gap_without_the_text(tmp_path, monkeypatch):
    from daodan.core import secret_mask

    _, manifest = manifest_of(tmp_path, {"shop.js": 'const db = "https://canary.example.org";'})
    premap.write(manifest)

    def unavailable(*args):
        raise ValueError("canary")

    monkeypatch.setattr(secret_mask, "mask_prompt", unavailable)
    record = discover(manifest)
    assert not record["sites"] and "canary" not in json.dumps(record)
    assert "protect" in record["gaps"][0]["detail"]


def test_an_inventory_gap_remains_visible_even_without_a_file_header(tmp_path, monkeypatch):
    monkeypatch.setattr(file_inventory, "MAX_FILE_BYTES", 64)
    _, manifest = manifest_of(tmp_path, {"large.py": "#" * 65, "read.py": "x = 0"})
    premap.write(manifest)
    record = discover(manifest)
    assert any(g.get("path") == "large.py" and g["kind"] == "file_too_large" for g in record["gaps"])


def test_files_the_inventory_left_out_give_one_gap_for_each_kind(tmp_path, monkeypatch):
    monkeypatch.setattr(file_inventory, "MAX_FILE_BYTES", 64)
    large = [f"orders-{i}.json" for i in range(7)]
    _, manifest = manifest_of(tmp_path, {**dict.fromkeys(large, "#" * 65), "read.py": "x = 0"})
    premap.write(manifest)
    events = []
    gap, = discover(manifest, events)["gaps"]
    assert (gap["kind"], gap["count"], gap["paths"]) == ("file_too_large", 7, large[:5])
    assert gap["detail"] == f"too large to read: 7 files ({', '.join(large[:5])} and 2 more)"
    assert [e["data"]["gap"] for e in events if e["kind"] == "gap" and e["data"]["gap"]["kind"] == "file_too_large"] == [gap]


def test_an_unlisted_directory_remains_visible_to_the_address_reader(tmp_path, monkeypatch):
    scandir = os.scandir

    def refusing(path="."):
        if not isinstance(path, int) and Path(os.fsdecode(path)).name == "locked":
            raise PermissionError(13, "Permission denied", os.fsdecode(path))
        return scandir(path)

    with monkeypatch.context() as patch:
        patch.setattr(os, "scandir", refusing)
        _, manifest = manifest_of(tmp_path, {"locked/api.py": "url = 'https://example.org'", "read.py": "x = 0"})
    premap.write(manifest)
    record = discover(manifest)
    assert not record["sites"]
    assert any(g.get("path") == "locked" and g["kind"] == "directory_unreadable" for g in record["gaps"])


def test_a_property_does_not_cite_an_unrelated_global(tmp_path):
    _, manifest = manifest_of(tmp_path, {"api.py": """
host = "other"
def pay(config):
    return f"https://{config.host}/"
"""})
    premap.write(manifest)
    site, = discover(manifest)["sites"]
    assert all("line" not in name for name in site["parts"][0] if name["name"] == "host")


def test_a_computed_part_keeps_the_whole_name_of_a_property(tmp_path):
    source = """
const host = "other", API_HOST = "other";
class Shop {
  #cart = 1;
  pay(config) {
    return [`https://${process.env.API_HOST}/orders`, `https://${config.host}/a`, `https://${this.host}/${this.#cart}`,
            `https://${build({ host })}/b`, `https://${host}/c`];
  }
}
"""
    _, manifest = manifest_of(tmp_path, {f"shop.{ext}": source for ext in ("js", "ts", "tsx")})
    premap.write(manifest)
    sites = discover(manifest)["sites"]
    assert len(sites) == 15
    for i in range(0, 15, 5):
        env, option, own, built, plain = ([[name["name"] for name in part] for part in s["parts"]] for s in sites[i:i + 5])
        assert env == [["process", "env", "API_HOST"]]
        assert option == [["config", "host"]]
        assert own == [["host"], ["#cart"]]
        assert built == [["build", "host"]] and plain == [["host"]]
        # Only the variable `host` is declared on line 2. The properties of that name are not.
        cited = [[name.get("line") for part in s["parts"] for name in part] for s in sites[i:i + 5]]
        assert cited == [[None] * 3, [None] * 2, [None] * 2, [None, 2], [2]]


def test_an_old_resolver_leaves_route_discovery_available(tmp_path, monkeypatch):
    from daodan.core import semantic_store

    _, manifest = manifest_of(tmp_path, {"api.py": "url = 'https://example.org'"})
    premap.write(manifest)
    monkeypatch.setattr(semantic_store, "RESOLVER_VERSION", 999)
    record = discover(manifest)
    assert not record["sites"] and "resolver" in record["gaps"][0]["detail"]


def test_a_cached_address_requires_the_same_resolver_and_reader(tmp_path, monkeypatch):
    from daodan.core import address_sites, semantic_store

    _, manifest = manifest_of(tmp_path, {"api.py": "url = 'https://example.org'"})
    premap.write(manifest)
    first = discover(manifest)
    assert first["sites"]
    with monkeypatch.context() as patch:
        patch.setattr(semantic_store, "RESOLVER_VERSION", semantic_store.RESOLVER_VERSION + 1)
        assert not address_sites.for_inventory(manifest, first["inventory_digest"])
        stale = discover(manifest)
        assert not stale["sites"] and stale["gaps"][0]["kind"] == "address_snapshot_missing"
    assert discover(manifest) == first
    monkeypatch.setattr(address_sites, "__file__", semantic_store.__file__)  # the code of another reader
    assert not address_sites.for_inventory(manifest, first["inventory_digest"])


def test_an_oversized_record_does_not_discard_the_routes(tmp_path, monkeypatch):
    from daodan.core import entry_points, stack_recognition

    _, manifest = manifest_of(tmp_path, {"api.py": "def pay(): pass\nurl = 'https://example.org/" + "a" * 4096 + "'"})
    premap.write(manifest)
    endpoint = {"protocol": "http", "method": "POST", "url": "/pay",
                "handler": {"path": "/work/api.py", "name": "pay", "line": 1}}

    def recorded(commands):
        return [{"root": "/work", "returncode": 0, "stderr": "", "stdout": json.dumps({"endpoints": [endpoint]})}
                for _ in commands]

    entry_points.write(manifest, runner=recorded)
    routes = entry_points.path(manifest).read_bytes()
    events = []
    with monkeypatch.context() as patch:
        patch.setattr(stack_recognition, "MAX_RECORD_BYTES", 2048)
        record = discover(manifest, events)
    assert not record["sites"] and record["gaps"][0]["kind"] == "address_record_too_large"
    assert any(e["data"]["gap"] == record["gaps"][0] for e in events if e["kind"] == "gap")
    assert entry_points.path(manifest).read_bytes() == routes
    rows, _ = entry_points.rows(entry_points.read_record(manifest))
    assert any(r.get("path") == "/pay" and r["symbol"] == "api.py::pay" for r in rows)
    recovered = discover(manifest)
    assert len(recovered["sites"]) == 1 and not recovered["gaps"]
    assert entry_points.path(manifest).read_bytes() == routes


def test_missing_reader_and_changed_source_are_visible_without_exposing_values(tmp_path):
    unread = [".env", "config.ini", "style.css", "values-1.toml", "values-2.toml", "values-3.toml", "values-4.toml"]
    project, manifest = manifest_of(tmp_path, {
        **dict.fromkeys(unread, "url = 'https://canary.example.org'"),
        "api.py": "url = 'https://example.org'",
        "broken.py": "url = 'https://example.org'\ndef (:\n",
        "broken.ts": "const url = 'https://example.org';\nfunction (:\n",
    })
    premap.write(manifest)
    (project / "api.py").write_text("url = 'https://changed.example.org'", encoding="utf-8")
    events = []
    record = discover(manifest, events)
    assert "canary" not in json.dumps(record)
    assert sorted((g["detail"], g["count"], g["paths"]) for g in record["gaps"]) == [
        ("no address reader for the format: 7 files (.toml, .env, .ini, .css)", 7, unread[:5]),
        ("source missing or different from the snapshot: 1 file (api.py)", 1, ["api.py"]),
        ("syntax errors may hide address candidates: 2 files (broken.py, broken.ts)", 2, ["broken.py", "broken.ts"])]
    emitted = [e["data"]["gap"] for e in events if e["kind"] == "gap"]
    assert [g for g in emitted if g["kind"] == "address_sites_unread"] == record["gaps"]


def test_unread_snapshot_and_edited_record_are_not_evidence(tmp_path):
    project = tmp_path / "input"
    project.mkdir()
    (project / "client.py").write_text("url = 'https://example.org'", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    file_inventory.write(project, manifest)
    premap.write(manifest)
    pending = discover(manifest)
    assert not pending["sites"] and pending["gaps"]
    snapshot.read_project(project, manifest)
    record = discover(manifest)
    assert len(record["sites"]) == 1
    from daodan.core import address_sites

    assert not address_sites.for_inventory(manifest, "other")
    address_sites.path(manifest).write_text("{}", encoding="utf-8")
    assert not address_sites.for_inventory(manifest, record["inventory_digest"])
    assert discover(manifest) == record


def test_address_links_keep_mentions_inferences_and_unknowns_apart(tmp_path):
    from daodan.core import flows, mcp_service

    _, manifest = manifest_of(tmp_path, {"pay.py": """
host = "api.telegram.org"
def pay():
    return f"https://{host}/bill?private=canary"
def cancel():
    return "https://other.example/cancel"
def user_input(host):
    return f"https://{host}/orders"
"""})
    premap.write(manifest)
    discover(manifest)
    links = flows.cached_links(manifest, [])
    paid, cancelled, unresolved = links["addresses"]
    assert (paid["function"], paid["host"], paid["grade"], paid["services"]) == (
        "pay.py::pay", "api.telegram.org", "inferred", ["telegram"])
    assert (cancelled["host"], cancelled["grade"], cancelled["services"]) == ("other.example", "mentioned", [])
    assert unresolved["host"] is None and unresolved["grade"] == "unresolved"
    assert not unresolved["services"] and "canary" not in json.dumps(links["addresses"])
    assert not any(e.get("observed") or e.get("type") == "usa" for e in links["edges"])
    trace = flows.trace(links, "pay.py::pay", "from")
    assert trace["addresses"] == [paid]
    page = mcp_service.MapService._flow_page(trace, "from", "codice", 1, manifest)
    assert page["addresses"] == [paid] and page["address_count"] == 1


def test_address_links_reject_an_edited_receipt_or_untrusted_authority(tmp_path):
    from daodan.core import address_sites, flows

    _, manifest = manifest_of(tmp_path, {"api.py": """
def redirect(settings):
    return f"https://{settings.host}/x"
def malformed():
    return "https://a.example:bad/"
def private():
    return "jdbc:sqlserver://db;password=q7;"
"""})
    premap.write(manifest)
    discover(manifest)
    links = flows.cached_links(manifest, [])
    assert len(links["addresses"]) == 3
    assert all(row["host"] is None for row in links["addresses"])
    assert "password" not in json.dumps(links["addresses"])
    address_sites.path(manifest).write_text("{}", encoding="utf-8")
    assert not flows.read_cached_links(manifest, [])
    assert not flows.cached_links(manifest, []).get("addresses")


def test_flow_addresses_reopen_in_the_app_without_creating_a_step(tmp_path):
    from contextlib import closing
    from daodan.core import app_view, project_file, project_rows
    from test_codebase_map_project_rows import envelope

    data = envelope()
    rows = [{"function": "src/a.py::run", "file": "src/a.py", "line": 2, "column": 7,
             "host": "other.example", "grade": "mentioned", "services": []}]
    data["flows"][0]["addresses"] = rows
    target = tmp_path / "saved.daodan"
    project_file.create(target, name="shop", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(data), {}))
    with closing(project_file.open_project(target)) as db:
        restored = project_rows.to_envelope(db)
    flow, = restored["flows"]
    assert flow["addresses"] == rows
    detail = app_view.flow(restored, flow["ref"])
    assert detail["addresses"] == rows and len(detail["steps"]) == 2


def test_only_the_authority_requires_proof(tmp_path):
    from daodan.core import flows

    _, manifest = manifest_of(tmp_path, {"shop.py": """
host = "example.org"
def view(item):
    return f"https://{host}/{item.id}"
def hidden(user):
    return f"https://{user}@example.org/a"
def altered(suffix):
    return f"https://example.org{suffix}/a"
def double():
    return 'https://first.example'
def double():
    return 'https://second.example'
"""})
    premap.write(manifest)
    discover(manifest)
    links = flows.cached_links(manifest, [])
    direct, private, suffix, first, second = links["addresses"]
    assert direct["grade"] == "inferred" and direct["host"] == "example.org"
    assert direct["declarations"] == [{"file": "shop.py", "line": 2}]
    assert private["host"] is None and suffix["host"] is None
    assert first["function"] is None and second["function"] is None


def test_static_addresses_follow_only_the_function_of_the_bound_route(tmp_path):
    from daodan.core import entry_points, flows, visual
    from test_codebase_map_manifest_entries import noir_route

    _, manifest = manifest_of(tmp_path, {"api.py": """def pay():
    return 'https://cash.example/orders'
def refund():
    return 'https://bank.example/credits'
"""})
    premap.write(manifest)
    # Keep the same source set as find_entry_points. A Noir-only run has a different cache key.
    endpoints = [noir_route("/pay", "POST", "api.py", "pay", 1)]
    entry_points.write(manifest, runner=lambda commands: [
        {"root": "/work", "returncode": 0, "stdout": json.dumps({"endpoints": endpoints}), "stderr": ""}
        for _ in commands])
    before = flows.cached_links(manifest, [])
    assert before["entries"] and "addresses" not in before
    discover(manifest)
    after = flows.cached_links(manifest, [])
    assert before["edges"] == after["edges"] and before["routes"] == after["routes"]
    rows, _ = visual._flows(manifest, {}, {}, {}, [], lambda *args, **kwargs: None)
    pay, = [item for item in rows if item["entry"] == "symbol:api.py::pay"]
    assert [item["host"] for item in pay["addresses"]] == ["cash.example"]
    assert not pay["steps"]
