'use strict';
// What a page shows of a login, for the exploration (`explore.cjs`): runs INSIDE the container, on the page Playwright
// holds. `observe(page, origin)` listens while the page loads and `read()` gives the evidence; `judge(evidence)`, pure,
// gives the page's `login` record, or null. It says what was seen, never whether a credential would pass.
//
// The evidence is what a standard names, none of it a framework's or a word on the page:
// - HTTP (RFC 9110): the document answered 401 (`http`, with its `WWW-Authenticate` as sent: `answerable` says whether
//   a scheme of it is one a browser answers with a user and a password); the addresses the page asked that answered
//   401 or 403 (`refused`) or did not answer (`unanswered`: the run has no network, and a backend that is not started
//   answers nothing, so a refusal is often not there to see). Addresses, not requests: an app that asks again gives
//   the same count.
// - HTML: the visible fields that ask for a credential, in every frame that is itself visible: `type=password` and the
//   `autocomplete` tokens `current-password`, `new-password`, `one-time-code`, `webauthn`, `username`.
// - OAuth 2.0 (RFC 6749, 4.1.1: `response_type` and `client_id`) and SAML (`SAMLRequest`): a navigation of the page to
//   another origin that carries them is a request to an identity provider (`external`).
//
// The fields are judged form by form (a field's `form` owner; those with none, together). A form with two passwords
// sets one: a sign-up or a change, not a login. A form that asks for one password, a one-time code or a passkey is a
// login, `marked` where a token says so (`current-password`, `one-time-code`, `webauthn`, or `username` beside the
// password) and no field is `new-password`. Not marked, it is one password field alone: a login whose fields carry no
// token, a login that writes `new-password` to stop the browser filling it, a sign-up with one password, or the field
// of an API key in a form of settings; the record says which case it cannot tell, it does not choose. A form that asks
// only for a `username` is the first step of a login that asks for the rest on the next one, or a recovery of the
// password: `username`, not marked.
// Declared limits: a sign-in and a sign-up shown together outside any `form` are read as one form that sets a
// password; a provider reached through a popup that carries no standard parameter (Firebase's handler) is not seen.
//
// Evaluated, not used: Mozilla's Fathom with its login ruleset (a trained model to keep, for pages with no standard
// attribute: the measure on real projects says whether it is needed); OWASP ZAP's authentication detection (a proxy,
// in Java); `@buttercup/locust` and `credential-field-detector` (lists of words on labels and names).
const FIELDS = 'input[type=password], input[autocomplete]';
const PAGE_REQUEST = new Set(['fetch', 'xhr']);

const FRAME = 2000; // ms a frame has to give its fields: one that does not answer has none, the exploration goes on
const ANSWERED = new Set(['basic', 'digest', 'ntlm', 'negotiate']); // the schemes a browser answers with a user and a password

// Whether a `WWW-Authenticate` value holds a challenge of a scheme in `ANSWERED` (RFC 9110, 11.6.1). Challenges and
// their parameters share the commas: a scheme is the word that starts a part and that no `=` follows.
// Evaluated: Chromium's own reading (`Fetch.authRequired` of CDP gives the scheme) asks to intercept every request of
// the page; the parsers on npm are not in the container, which has Playwright alone.
// shortcut: a comma in a quoted string after an escaped quote splits that string; read the quoted strings by the
// grammar when a challenge of a project is found read wrong.
function answerable(challenge) {
  const parts = [''];
  let quoted = false;
  for (let at = 0; at < challenge.length; at++) {
    if (challenge[at] === '"' && challenge[at - 1] !== '\\') quoted = !quoted;
    if (challenge[at] === ',' && !quoted) parts.push(''); else parts[parts.length - 1] += challenge[at];
  }
  return parts.some(part => {
    const [word, ...rest] = part.trim().split(' ');
    return !word.includes('=') && !rest.join('').startsWith('=') && ANSWERED.has(word.toLowerCase());
  });
}

// In the page: the visible fields of one document, as `{password, tokens, form}`; `form` numbers the field's form
// owner, the same for those with none. An attribute's value has no grammar beyond words between white space: a
// regular expression splits it.
const fieldsIn = elements => {
  const forms = [];
  return elements
    .filter(element => element.checkVisibility({ visibilityProperty: true, opacityProperty: true }))
    .map(element => ({ password: element.type === 'password',
      tokens: (element.getAttribute('autocomplete') || '').toLowerCase().split(/\s+/).filter(Boolean),
      form: forms.includes(element.form) ? forms.indexOf(element.form) : forms.push(element.form) - 1 }));
};

// The identity protocol a request speaks, from its query and its form body; null for any other request.
function protocolOf(url, body) {
  for (const given of [url.searchParams, new URLSearchParams(body || '')]) {
    if (given.has('response_type') && given.has('client_id')) return 'oauth';
    if (given.has('SAMLRequest')) return 'saml';
  }
  return null;
}

// Where an address leaves the app for: the other origin and the protocol; null for an address of the app. A query
// carries a state or a code, which are not kept.
function provider(address, origin, body) {
  let url;
  try { url = new URL(address, origin); } catch (error) { return null; }
  if (url.origin === origin || !url.protocol.startsWith('http')) return null;
  return { origin: url.origin, protocol: protocolOf(url, body) };
}

function observe(page, origin) {
  const seen = { document: null, refused: new Set(), unanswered: new Set(), exit: null };
  const asked = request => request.url().split('?')[0]; // the address without its query: what is counted once
  const mainDocument = request => {
    try { return request.isNavigationRequest() && request.frame() === page.mainFrame(); }
    catch { return false; } // no frame yet
  };
  page.on('request', request => {
    if (!mainDocument(request)) return;
    const there = provider(request.url(), origin, request.postData());
    if (there) seen.exit = there;
  });
  page.on('response', response => {
    const request = response.request(), status = response.status();
    if (mainDocument(request)) {
      const challenge = response.headers()['www-authenticate'];
      seen.document = { status, ...(challenge ? { challenge } : {}) }; // whole: the host shortens it after its mask (`app._exploration`)
    } else if (PAGE_REQUEST.has(request.resourceType()) && (status === 401 || status === 403)) seen.refused.add(asked(request));
  });
  page.on('requestfailed', request => { // a navigation aborts the requests of the page it leaves: not a missing answer
    if (PAGE_REQUEST.has(request.resourceType()) && (request.failure() || {}).errorText !== 'net::ERR_ABORTED') seen.unanswered.add(asked(request));
  });
  // a frame the page hides (a silent renewal of the session, a widget kept off screen) shows the user nothing
  const shown = async frame => {
    for (let one = frame; one.parentFrame(); one = one.parentFrame()) if (!await (await one.frameElement()).isVisible()) return false;
    return true;
  };
  const fieldsOf = async (frame, number) => (await shown(frame) ? await frame.locator(FIELDS).evaluateAll(fieldsIn) : [])
    .map(field => ({ ...field, form: `${number}.${field.form}` }));
  return {
    mainDocument,
    exit: () => seen.exit,
    forget: () => { seen.exit = null; }, // before a press: the exit read after it is the press's own
    async read() {
      const fields = [];
      for (const [number, frame] of page.frames().entries()) {
        let timer;
        const late = new Promise(resolve => { timer = setTimeout(resolve, FRAME, []); });
        fields.push(...await Promise.race([fieldsOf(frame, number).catch(() => []), late]));
        clearTimeout(timer);
      }
      return { document: seen.document, exit: seen.exit, refused: seen.refused.size, unanswered: seen.unanswered.size, fields };
    },
  };
}

const ASKS = ['password', 'one-time-code', 'webauthn', 'username'];

// Whether the tokens of one form's fields, as `{password, tokens}`, say that it signs in and sets no password.
function marked(form) {
  const has = token => form.some(field => field.tokens.includes(token));
  return !has('new-password') && (has('current-password') || has('one-time-code') || has('webauthn') ||
    (form.filter(field => field.password).length === 1 && has('username')));
}

// The page's `login` record from `{landed, document, refused, unanswered, exit, fields}`, or null where it shows no
// login. `landed` is null where the page left the app.
function judge(evidence) {
  const { landed, document, exit, fields = [] } = evidence;
  if (document && document.status === 401) return { kind: 'http', ...(document.challenge ? { challenge: document.challenge } : {}) };
  if (!landed && exit && exit.protocol) return { kind: 'external', ...exit };
  const forms = new Map();
  for (const field of fields) forms.set(field.form, [...(forms.get(field.form) || []), field]);
  const found = [];
  for (const form of forms.values()) {
    const has = token => form.some(field => field.tokens.includes(token));
    const passwords = form.filter(field => field.password).length;
    if (passwords > 1) continue; // it sets a password
    let asks = ASKS.slice(0, 3).filter(one => (one === 'password' ? passwords || has('current-password') : has(one)));
    if (!asks.length && has('username') && !has('new-password')) asks = ['username']; // a first step, or a recovery
    if (asks.length) found.push({ asks, marked: marked(form) });
  }
  if (!found.length) return null;
  const signs = found.some(form => form.marked), kept = found.filter(form => form.marked === signs).flatMap(form => form.asks);
  return { kind: 'form', asks: ASKS.filter(one => kept.includes(one)), marked: signs,
    ...(evidence.refused ? { refused: evidence.refused } : {}), ...(evidence.unanswered ? { unanswered: evidence.unanswered } : {}) };
}

module.exports = { observe, judge, marked, provider, fieldsIn, answerable };
