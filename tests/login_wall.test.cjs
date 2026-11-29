"use strict";
// The judgement of `login_wall.cjs`, with the evidence given: no browser. The reading of a real page is the
// exploration's own test (tests/test_codebase_map_dynamic_explore.py, Modal).
const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const { judge, provider, fieldsIn } = require(path.join(__dirname, "../daodan/core/dynamic/login_wall.cjs"));
const APP = "http://localhost:5173";
const field = (password, ...tokens) => ({ password, tokens, form: "0.0" });
const inForm = (form, one) => ({ ...one, form });
const at = (fields, more = {}) => ({ landed: `${APP}/`, document: { status: 200 }, refused: 0, unanswered: 0, exit: null, fields, ...more });

test("a form that asks for one password beside a user name is a marked login", () => {
  assert.deepEqual(judge(at([field(false, "username"), field(true)])), { kind: "form", asks: ["password"], marked: true });
  assert.deepEqual(judge(at([field(true, "current-password")])), { kind: "form", asks: ["password"], marked: true });
});

test("one password field that no token marks is a login the record does not vouch for", () => {
  assert.deepEqual(judge(at([field(false), field(true)])), { kind: "form", asks: ["password"], marked: false }); // an API key, or a login with no token
  assert.deepEqual(judge(at([field(false, "username"), field(true, "new-password")])).marked, false); // a sign-up, or a login that stops the filling
});

test("a form that asks only for a user name is a first step the record does not vouch for", () => {
  assert.deepEqual(judge(at([field(false, "username")])), { kind: "form", asks: ["username"], marked: false });
  assert.equal(judge(at([field(false, "email")])), null); // a newsletter: no login identifier
  assert.equal(judge(at([field(false, "username"), field(false, "new-password")])), null); // a sign-up's name, no password field
  assert.deepEqual(judge(at([field(false, "username"), field(true)])).asks, ["password"]); // with the password, the password is asked
});

test("what the page was refused is kept beside the login", () => {
  assert.deepEqual(judge(at([field(true, "current-password")], { refused: 2, unanswered: 1 })),
    { kind: "form", asks: ["password"], marked: true, refused: 2, unanswered: 1 });
});

test("a one-time code and a passkey are asked for by their own tokens", () => {
  assert.deepEqual(judge(at([field(false, "one-time-code")])), { kind: "form", asks: ["one-time-code"], marked: true });
  assert.deepEqual(judge(at([field(false, "username", "webauthn")])).asks, ["webauthn"]);
});

test("a form with two passwords sets one: not a login", () => {
  assert.equal(judge(at([field(true, "current-password"), field(true, "new-password"), field(true, "new-password")])), null);
  assert.equal(judge(at([field(false, "email"), field(true), field(true)])), null); // one confirms the other
});

test("the forms are judged one by one: a sign-in beside a sign-up is a login", () => {
  const signIn = [field(false, "username"), field(true, "current-password")].map(one => inForm("0.0", one));
  const signUp = [field(false, "email"), field(true, "new-password"), field(true, "new-password")].map(one => inForm("0.1", one));
  assert.deepEqual(judge(at([...signIn, ...signUp])), { kind: "form", asks: ["password"], marked: true });
  const settings = inForm("1.0", field(true)); // an unmarked field in another frame does not unmark the login
  assert.deepEqual(judge(at([...signIn, settings])), { kind: "form", asks: ["password"], marked: true });
});

test("a page with no credential field is not a login, whatever was refused", () => {
  assert.equal(judge(at([field(false, "email"), field(false, "name")], { refused: 3 })), null);
  assert.equal(judge(at([])), null);
});

test("a document answered 401 is an HTTP login, with its challenge", () => {
  assert.deepEqual(judge(at([], { document: { status: 401, challenge: 'Basic realm="x"' } })), { kind: "http", challenge: 'Basic realm="x"' });
  assert.equal(judge(at([], { document: { status: 403 } })), null); // refused, not asked who it is
});

test("a page sent to an identity provider is an external login; any other exit is not", () => {
  const oauth = provider("https://id.example/authorize?response_type=code&client_id=abc&state=secret", APP);
  assert.deepEqual(oauth, { origin: "https://id.example", protocol: "oauth" });
  assert.deepEqual(judge(at([], { landed: null, exit: oauth })), { kind: "external", origin: "https://id.example", protocol: "oauth" });
  assert.equal(judge(at([], { landed: null, exit: provider("https://example.com/pricing", APP) })), null);
});

test("the provider is read from a form body too, and an address of the app is none", () => {
  assert.equal(provider("https://id.example/sso", APP, "SAMLRequest=abc&RelayState=x").protocol, "saml");
  assert.equal(provider("/authorize?response_type=code&client_id=abc", APP), null);
  assert.equal(provider("mailto:a@example.com", APP), null);
  assert.equal(provider("https://example.com/?client_id=abc", APP).protocol, null); // one of the two is not a request
});

test("only the visible fields are read, with their tokens and their form", () => {
  const a = {}, b = {};
  const input = (type, autocomplete, form, visible = true) => ({ type, form, getAttribute: () => autocomplete, checkVisibility: () => visible });
  assert.deepEqual(fieldsIn([input("password", null, a), input("text", "Section-A \n\tCurrent-Password", a), input("password", "off", a, false),
    input("password", null, null), input("text", "username", b), input("text", "email", null)]),
    [{ password: true, tokens: [], form: 0 }, { password: false, tokens: ["section-a", "current-password"], form: 0 },
      { password: true, tokens: [], form: 1 }, { password: false, tokens: ["username"], form: 2 }, { password: false, tokens: ["email"], form: 1 }]);
});
