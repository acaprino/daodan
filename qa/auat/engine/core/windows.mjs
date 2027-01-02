// The windows of Windows itself, such as the choice of a folder: the page cannot see them, agent-desktop can. And the real mouse.
// What it reads is text of the screen: it stays in memory, and only codes leave from here.
import { execFile } from 'node:child_process';
import path from 'node:path';
import { promisify } from 'node:util';
import { alive } from './cases.mjs';
import { Stop } from './outcome.mjs';
import { powershell } from './session.mjs';

const run = promisify(execFile);
const EXE = path.join(import.meta.dirname, '../node_modules/agent-desktop/bin/agent-desktop-win32-x64.exe');

async function ask(s, ...words) {
  alive();
  const env = { ...process.env, AGENT_DESKTOP_HOME: path.join(s.root, 'agent-desktop') };
  const { stdout } = await run(EXE, words, { env, timeout: 60_000, maxBuffer: 64 << 20 }).catch((error) => error);
  let answer;
  try { answer = JSON.parse(stdout); } catch { throw new Stop('WINDOWS_NO_RESPONSE'); }
  if (!answer.ok) throw new Stop(`WINDOWS_${answer.error.code}`);
  return answer.data;
}

/** The windows of the program that are open now, by id. */
export async function windows(s) {
  const data = await ask(s, 'list-windows');
  return (data.windows ?? data).filter((one) => one.pid === s.child.pid).map((one) => one.id);
}

/** Presses the control with this Windows number. A name would change with the language: "Annulla" in Italian, "Cancel" on the VM. */
export async function press(s, window, number) {
  const { matches } = await ask(s, 'find', '--window-id', window, '--role', 'button', '--native-id', String(number), '--timeout-ms', '20000');
  if (matches.length !== 1) throw new Stop(matches.length ? 'DUPLICATE_BUTTON' : 'MISSING_BUTTON');
  await ask(s, 'click', matches[0].ref_id, '--timeout-ms', '20000');
}

/** A click of the real mouse in the middle of `target`: it goes through Windows, not through the page. Only for a case marked @apart. */
export async function mouse(target) {
  const at = await target.evaluate((one) => { const box = one.getBoundingClientRect(); return [(window.screenX + box.x + box.width / 2) * devicePixelRatio, (window.screenY + box.y + box.height / 2) * devicePixelRatio].map(Math.round); });
  const moved = await powershell(`Add-Type -Namespace Auat -Name Mouse -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [DllImport("user32.dll")] public static extern void mouse_event(int flags, int dx, int dy, int data, int extra);'
    [void][Auat.Mouse]::SetProcessDPIAware(); [Auat.Mouse]::SetCursorPos($env:AT_X, $env:AT_Y); [Auat.Mouse]::mouse_event(2, 0, 0, 0, 0); [Auat.Mouse]::mouse_event(4, 0, 0, 0, 0)`, { AT_X: String(at[0]), AT_Y: String(at[1]) });
  if (moved !== 'True') throw new Stop('BLOCKED_DESKTOP_INACTIVE'); // seen with a Remote Desktop connected that nobody was looking at
}
