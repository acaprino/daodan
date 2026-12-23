'use strict';
// The page of pairs of `layout.md`: for each clue a change with a known answer and a correct case that looks like it.
// Every page goes through the explorer with the measure in it, as an app would.
//
//   python -B benchmarks/ui-flows-auth/layout_driver.py <folder>
//   DAODAN_PLAYWRIGHT=<playwright-core> CHROMIUM=<browser> node benchmarks/ui-flows-auth/layout_cases.cjs <folder>
const http = require('node:http'), fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { explore } = require(path.resolve(process.argv[2], 'explore.cjs'));

const STYLE = '<style>body{margin:0;font:16px sans-serif}button{display:block;width:120px;height:30px;margin:0 0 10px;padding:0}' +
  '.over{position:fixed;left:0;right:0;background:#fff}</style>';
const on = body => `<script>const $ = id => document.getElementById(id); const add = (html, at = 'beforeend') => document.body.insertAdjacentHTML(at, html);
$('go').onclick = () => { ${body} };</script>`;
const GO = '<button id=go>Go</button>', NEXT = '<button id=next>Next</button>', PAY = '<button id=pay>Pay</button>';
const toast = more => `add('<div class=over role=status style="bottom:0;height:40px${more || ''}">Saved</div>');`;

// The third value is the answer for the press on «Go»: the shifts as `x,y: names`, the names of the others. Nothing else may
// be there. The fourth, where there is one, is what the explorer must still have seen with the measure beside it.
const CASES = {
  'notice adds padding': [GO + NEXT, `${toast()} document.body.style.paddingTop = '48px';`, { moved: { '0,48': ['Go', 'Next'] } }],
  'notice over free space': [GO + NEXT, toast(), {}],
  'banner over a button': [GO + '<div style="position:fixed;bottom:5px">' + PAY + '</div>', toast(';height:60px'), { covered: ['Pay'] }],
  'veil that lets the pointer through': [GO + PAY, toast(';top:0;height:auto;pointer-events:none;opacity:.5'), {}],
  'box drawn over its own field': ['<style>label{position:relative;display:block;height:30px}label i{position:absolute;inset:0}</style>' + GO +
    '<label><input type=checkbox id=box>News</label>', `$('box').insertAdjacentHTML('afterend', '<i></i>');`, {}],
  'content shifted by a transform': [GO + '<main id=main>' + NEXT + '</main>', `$('main').style.transform = 'translateY(20px)';`, { moved: { '0,20': ['Next'] } }],
  'transform on a decoration': [GO + NEXT + '<hr id=line>', `$('line').style.transform = 'translateY(20px)';`, {}],
  'panel beside the content': ['<div style="display:flex"><aside id=side></aside><main>' + GO + NEXT + '</main></div>',
    `$('side').style.width = '200px';`, { moved: { '200,0': ['Go', 'Next'] } }],
  'list written again': [GO + '<div id=list><button>One</button><button>Two</button></div>', `$('list').innerHTML = $('list').innerHTML;`, { replaced: ['One', 'Two'] }],
  'row changed in place': [GO + '<div id=list><button>One</button><button>Two</button><p>0</p></div>', `$('list').lastChild.textContent = '1';`, {}],
  'button that changes name': [GO + NEXT, `$('go').textContent = 'Stop';`, {}],
  'button that goes away': [NEXT + GO, `$('go').remove();`, { gone: ['Go'] }],
  'button that stays, off': [NEXT + GO, `$('go').disabled = true;`, {}],
  'first of three alike goes': [GO + '<div id=list><button>Delete</button><button>Delete</button><button>Delete</button></div>', `$('list').firstChild.remove();`,
    { moved: { '0,-40': ['Delete', 'Delete'] }, gone: ['Delete'] }],
  'row added at the end': [GO + '<div id=list><button>Delete</button><button>Delete</button></div>', `$('list').insertAdjacentHTML('beforeend', '<button>Delete</button>');`, {}],
  'page sent back to the top': ['<div class=over style="top:0"><button>Menu</button></div><div style="height:1500px"></div>' + GO + NEXT + '<div style="height:1500px"></div>',
    `scrollTo(0, scrollY - 100);`, { scrolled: '0,-100' }],
  'control that moves by itself': ['<div id=ticker style="position:relative"><button>News</button></div>' + GO + `<script>setInterval(() => {
    document.getElementById('ticker').style.left = (Date.now() / 20) % 300 + 'px'; }, 20)</script>`, '', {}, p => p.layout_ms < 600],
  'control in a shadow root, covered': [GO + `<div id=host></div><script>document.getElementById('host').attachShadow({ mode: 'open' }).innerHTML =
    '<button style="height:30px">Inner</button>';</script>`, toast(';top:35px;height:60px'), { covered: ['Inner'] }],
  'control in a shadow root, left alone': [GO + `<div id=host></div><script>document.getElementById('host').attachShadow({ mode: 'open' }).innerHTML =
    '<button style="height:30px">Inner</button>';</script>`, toast(), {}],
  'dialog in the top layer': [GO + NEXT + '<dialog id=ask style="margin:0;inset:300px auto auto 300px"><button>Yes</button></dialog>', `$('ask').showModal();`, { covered: ['Go', 'Next'] }],
  'menu that opens on free space': [GO + NEXT + '<div id=menu popover style="margin:0;inset:300px auto auto 300px"><button>Copy</button></div>', `$('menu').showPopover();`, {}],
  'control in a frame of another site': [GO + NEXT + '<iframe src="//localhost:PORT/inside"></iframe>', `${toast()} document.body.style.paddingTop = '48px';`, { moved: { '0,48': ['Go', 'Next'] } }],
  'menu that closes by itself over the others': [GO + '<div id=rows>' + [1, 2, 3, 4, 5, 6, 7, 8].map(n => `<button>Row ${n}</button>`).join('') + '</div>',
    `add('<div id=menu class=over style="top:35px;height:400px"><button style="margin-top:360px">Undo</button></div>'); setTimeout(() => $('menu').remove(), 2500);`,
    { covered: [1, 2, 3, 4, 5, 6, 7, 8].map(n => `Row ${n}`) }, p => p.revealed?.some(c => c.name === 'Undo')],
  'page that listens to its scrolling': ['<div style="height:1500px"></div>' + GO + '<script>function onScrolled() {} addEventListener("scroll", () => onScrolled())</script>',
    '', {}, p => p.calls.some(call => call.name === 'onScrolled')],
  'page loaded again': [GO + NEXT, `location.reload();`, { another: true }],
  'content that comes late': ['<div id=late></div>' + GO + NEXT, `setTimeout(() => { $('late').style.height = '60px'; }, 200);`, { moved: { '0,60': ['Go', 'Next'] } }],
  'movement that starts late': [GO + '<main id=main style="transition:transform .1s .6s">' + NEXT + '</main>', `$('main').style.transform = 'translateY(40px)';`, { moved: { '0,40': ['Next'] } }],
  'movement drawn in steps': [GO + '<main id=main style="transition:transform .7s">' + NEXT + '</main>', `$('main').style.transform = 'translateY(40px)';`, { moved: { '0,40': ['Next'] } }],
};

const names = list => (list || []).map(c => c.name);
function answer(found) {
  const said = {};
  if (found.moved) said.moved = Object.fromEntries(found.moved.map(shift => [shift.by.join(), names(shift.controls)]));
  for (const kind of ['covered', 'gone', 'replaced']) if (found[kind]) said[kind] = names(found[kind]);
  if (found.scrolled) said.scrolled = found.scrolled.join();
  return said;
}

(async () => {
  const list = Object.entries(CASES), out = fs.mkdtempSync(path.join(os.tmpdir(), 'daodan-layout-'));
  const server = http.createServer((req, res) => {
    const found = list[Number(req.url.slice(1))];
    res.setHeader('content-type', 'text/html');
    res.end(found ? `<!doctype html><title>${found[0]}</title>${STYLE}${found[1][0].replace('PORT', server.address().port)}${on(found[1][1])}`
      : '<!doctype html><title>none</title><button>Inside</button>');
  }).listen(0, '127.0.0.1');
  await new Promise(ok => server.once('listening', ok));
  const address = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
  const pilot = { left: () => [], close: async () => {}, visit: async () => {
    const context = await browser.newContext();
    return { context, page: await context.newPage(), close: () => context.close(), counted: true };
  } };
  let wrong = 0;
  const totals = { boxes: 0, agree: 0, covered: 0, refused: 0 }, times = { layout_ms: 0, press_ms: 0, gesture_ms: 0 };
  try {
    // Six explorations at once, each of its own pages: a page is explored alone, so the answers are the same.
    const parts = Array.from({ length: 6 }, (_, part) => list.map((_, i) => `/${i}`).filter((_, i) => i % 6 === part));
    await Promise.all(parts.map((seeds, part) => explore({ address }, out, String(part), seeds.slice(1), { ...pilot, first: seeds[0] })));
    const pages = parts.flatMap((_, part) => JSON.parse(fs.readFileSync(path.join(out, `explore-${part}.json`), 'utf8')).pages);
    for (const [i, [name, [, , expect, seen]]] of list.entries()) {
      const press = pages.find(page => new URL(page.url).pathname === `/${i}`)?.controls.find(c => c.name === 'Go');
      const said = !press || press.state !== 'pressed' || press.layout?.failed ? { none: press } : press.layout ? answer(press.layout) : { another: true };
      if (seen && !said.none && !seen(press)) said.not_seen = { layout_ms: press.layout_ms, calls: press.calls?.map(call => call.name), revealed: names(press.revealed) };
      const right = JSON.stringify(said) === JSON.stringify(expect);
      if (!right) wrong += 1;
      for (const key in totals) totals[key] += press?.layout?.check?.[key] || 0;
      for (const key in times) times[key] += press?.[key] || 0;
      console.log(`${right ? 'ok   ' : 'WRONG'} ${name}${right ? '' : `\n      expected ${JSON.stringify(expect)}\n      found    ${JSON.stringify(said)}`}`);
    }
  } finally { await browser.close(); server.close(); fs.rmSync(out, { recursive: true, force: true }); }
  console.log(`${list.length - wrong} of ${list.length} right; Playwright agrees on ${totals.agree} of ${totals.boxes} boxes and refuses ${totals.refused} of ${totals.covered} covered`);
  console.log(`the measure adds ${(100 * times.layout_ms / times.press_ms).toFixed(1)} % to the presses, ${(100 * times.layout_ms / times.gesture_ms).toFixed(1)} % to their gestures alone`);
  process.exit(wrong ? 1 : 0);
})();
