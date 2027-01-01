import path from 'node:path';

import { matchDependencies } from '../../../matchDependencies.js';
import { Payload } from '../../../payload/index.js';
import { bundledParser } from '../bundledParser.js';

import type { BaseProvider, ProviderFile } from '../../../provider/base.js';
import type { Node } from 'web-tree-sitter';

// A page, or a server template that writes one, loads a package from a CDN with a <script src> or a <link href>.
export const pageFile =
  /\.(?:html?|xhtml|cshtml|razor|jsp|erb|ejs|hbs|handlebars|mustache|njk|twig|jinja2?|j2|liquid|gohtml|tmpl)$|\.blade\.php$/i;
const maxFileSize = 500_000;
// Keep included vendor pages. Documentation, examples and test fixtures have a separate scope.
const notTheProject =
  /(?:^|\/)(?:docs?|examples?|fixtures?|tests?|__tests__|__fixtures__|testdata|node_modules|generated)(?:\/|$)/i;
const cdnHost =
  /(?:cdn|fastly)\.jsdelivr\.net|unpkg\.com|code\.jquery\.com|(?:ajax|fonts)\.googleapis\.com|code\.ionicframework\.com/i;

// npm names are lower case; a scope starts with `@`.
const npmName = /^(?:@[a-z0-9][\w.-]*\/)?[a-z0-9][\w.-]*$/;

/**
 * The libraries of Google Hosted Libraries (https://developers.google.com/speed/libraries) by their npm name. AngularJS
 * gives `ajax.googleapis.com/ajax/libs/angularjs/<version>/` in its own download guide.
 */
const googleLibraries = new Map([
  ['angularjs', 'angular'],
  ['bootstrap', 'bootstrap'],
  ['d3js', 'd3'],
  ['jquery', 'jquery'],
  ['jqueryui', 'jquery-ui'],
  ['threejs', 'three'],
]);

/** `name@version` or `@scope/name@version` at the start of `segments`, the version optional. */
function named(segments: string[]): { name: string; version: string } | undefined {
  const scoped = segments[0]?.startsWith('@');
  const spec = scoped ? `${segments[0]}/${segments[1] ?? ''}` : (segments[0] ?? '');
  const at = spec.indexOf('@', scoped ? 1 : 0);
  const name = at === -1 ? spec : spec.slice(0, at);
  return npmName.test(name) ? { name, version: at === -1 ? '' : spec.slice(at + 1) } : undefined;
}

function webUrl(address: string): undefined | URL {
  try {
    const url = new URL(address.startsWith('//') ? `https:${address}` : address);
    return url.protocol === 'https:' || url.protocol === 'http:' ? url : undefined;
  } catch {
    return undefined;
  }
}

/**
 * The npm package and version that a CDN address serves, when its scheme names one: jsDelivr
 * (`/npm/package@version/file`), unpkg (`/package@version/file`), and the CDN a project gives for its own files
 * (jQuery at code.jquery.com, Ionicons 2 at code.ionicframework.com, Google Hosted Libraries).
 */
export function cdnPackage(address: string): { name: string; version: string } | undefined {
  const url = webUrl(address);
  return url && packageAt(url);
}

function packageAt(url: URL): { name: string; version: string } | undefined {
  const host = url.hostname.toLowerCase();
  const parts = url.pathname.split('/').filter(Boolean);
  if (host === 'cdn.jsdelivr.net' || host === 'fastly.jsdelivr.net') {
    return parts[0] === 'npm' ? named(parts.slice(1)) : undefined;
  }
  // unpkg's file browser and its own routes (/browse/…, /-/…) name no package in their first segment.
  if (host === 'unpkg.com')
    return parts[0] === '-' ? undefined : named(parts[0] === 'browse' ? parts.slice(1) : parts);
  if (host === 'code.jquery.com') {
    const file = /^jquery-(\d+\.\d+(?:\.\d+)?)(?:\.slim)?(?:\.min)?\.js$/.exec(parts[0] ?? '');
    if (file && parts.length === 1) return { name: 'jquery', version: file[1] };
    return parts[0] === 'ui' && parts.length > 2
      ? { name: 'jquery-ui', version: parts[1] }
      : undefined;
  }
  if (host === 'code.ionicframework.com') {
    return parts[0] === 'ionicons' && parts.length > 2
      ? { name: 'ionicons', version: parts[1] }
      : undefined;
  }
  if (host === 'ajax.googleapis.com' && parts[0] === 'ajax' && parts[1] === 'libs') {
    const name = googleLibraries.get(parts[2] ?? '');
    return name && parts.length > 4 ? { name, version: parts[3] } : undefined;
  }
  return undefined;
}

const loadsResource = new Set(['stylesheet', 'preload', 'modulepreload', 'prefetch', 'icon']);

function attribute(tag: Node, key: string): Node | undefined {
  return tag.namedChildren
    .find(
      (child) => child.type === 'attribute' && child.firstNamedChild?.text.toLowerCase() === key
    )
    ?.descendantsOfType('attribute_value')[0];
}

interface Reference {
  address: string;
  line: number;
  stylesheet?: boolean;
}

/** The bundled Vue grammar reads HTML start tags, including those in server templates. */
export async function pageReferences(content: string): Promise<Reference[]> {
  const parser = await bundledParser('vue');
  const tree = parser.parse(content);
  if (!tree) return [];
  const found: Reference[] = [];
  try {
    for (const tag of tree.rootNode.descendantsOfType(['start_tag', 'self_closing_tag'])) {
      const name = tag.firstNamedChild?.text.toLowerCase();
      if (name !== 'script' && name !== 'link') continue;
      let stylesheet = false;
      if (name === 'link') {
        const rel = attribute(tag, 'rel')?.text.toLowerCase().split(/\s+/);
        if (!rel?.some((part) => loadsResource.has(part))) continue;
        stylesheet = rel.includes('stylesheet');
      }
      const resource = attribute(tag, name === 'script' ? 'src' : 'href');
      if (resource?.text.trim()) {
        found.push({
          address: resource.text.trim(),
          line: resource.startPosition.row + 1,
          ...(name === 'link' && { stylesheet }),
        });
      }
    }
    return found;
  } finally {
    tree.delete();
  }
}

// The public CSS API names at least one family. Preconnect hints and local fonts are insufficient.
function googleFonts(url: URL): boolean {
  return Boolean(
    url.host === 'fonts.googleapis.com' &&
      (url.pathname === '/css' || url.pathname === '/css2') &&
      url.searchParams.get('family')?.trim()
  );
}

/** Packages and services declared by a page in the module. */
export async function detectPageReferences(
  files: ProviderFile[],
  provider: BaseProvider
): Promise<false | Payload> {
  let payload: Payload | undefined;
  for (const file of files) {
    if (file.type !== 'file' || !pageFile.test(file.name)) continue;
    const relative = path.relative(provider.basePath, file.fp).split(path.sep).join('/');
    if (notTheProject.test(path.posix.dirname(relative))) continue;
    const content = await provider.open(file.fp, maxFileSize);
    if (!content || content.includes('\0') || !cdnHost.test(content)) continue;
    for (const { address, line, stylesheet } of await pageReferences(content)) {
      const url = webUrl(address);
      if (!url || url.username || url.password) continue;
      if (stylesheet && googleFonts(url)) {
        payload ??= new Payload({ name: null, folderPath: file.fp });
        payload.path.add(file.fp);
        payload.addTech('googlefonts', {
          reason: ['Google Fonts stylesheet'],
          evidence: [{ kind: 'source', value: 'fonts.googleapis.com', path: file.fp, line }],
        });
        continue;
      }
      const served = packageAt(url);
      if (!served) continue;
      if (
        stylesheet !== false &&
        (url.host === 'cdn.jsdelivr.net' || url.host === 'fastly.jsdelivr.net')
      ) {
        payload ??= new Payload({ name: null, folderPath: file.fp });
        payload.path.add(file.fp);
        payload.addTech('jsdelivr', {
          reason: ['jsDelivr npm resource'],
          evidence: [{ kind: 'source', value: url.host, path: file.fp, line }],
        });
      }
      // Only a page that gives a technology is a path of the module.
      if (matchDependencies([served.name], 'npm').size === 0) continue;
      payload ??= new Payload({ name: null, folderPath: file.fp });
      payload.path.add(file.fp);
      payload.addDependencyTechs([served.name], { type: 'npm', file: file.fp, line });
    }
  }
  return payload && payload.techs.size > 0 ? payload : false;
}
