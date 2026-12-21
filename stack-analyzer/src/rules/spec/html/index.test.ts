import path from 'node:path';

import { describe, expect, it, test } from 'vitest';

import { cdnPackage, pageReferences } from './index.js';
import { analyser } from '../../../analyser/index.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import '../../../autoload.js';

describe('pages that load a package from a CDN', () => {
  it.each([
    [
      'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
      'bootstrap',
      '5.3.2',
    ],
    [
      'https://cdn.jsdelivr.net/npm/@popperjs/core@2.11.8/dist/umd/popper.min.js',
      '@popperjs/core',
      '2.11.8',
    ],
    ['//fastly.jsdelivr.net/npm/htmx.org/dist/htmx.min.js', 'htmx.org', ''],
    [
      'https://unpkg.com/bootstrap-material-design@4.1.1/dist/css/bootstrap-material-design.min.css',
      'bootstrap-material-design',
      '4.1.1',
    ],
    ['https://unpkg.com/react@18/umd/react.production.min.js', 'react', '18'],
    ['http://code.jquery.com/jquery-3.1.0.min.js', 'jquery', '3.1.0'],
    ['https://code.jquery.com/jquery-3.2.1.slim.min.js', 'jquery', '3.2.1'],
    ['https://code.jquery.com/ui/1.13.2/jquery-ui.min.js', 'jquery-ui', '1.13.2'],
    ['https://ajax.googleapis.com/ajax/libs/angularjs/1.6.7/angular.js', 'angular', '1.6.7'],
    ['//code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css', 'ionicons', '2.0.1'],
    ['https://unpkg.com/browse/bootstrap@5.3.2/dist/', 'bootstrap', '5.3.2'],
  ])('should read %s as %s', (...[address, name, version]) => {
    expect(cdnPackage(address)).toStrictEqual({ name, version });
  });

  it.each([
    'https://cdn.jsdelivr.net/gh/user/repo@1.0/file.js',
    'https://code.jquery.com/jquery-migrate-3.4.1.min.js',
    'https://ajax.googleapis.com/ajax/libs/unknown/1.0/x.js',
    'https://cdn.example.com/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
    'https://unpkg.com/',
    'static/js/bootstrap.min.js',
    "{{ url_for('static', filename='bootstrap.css') }}",
    'javascript:void(0)',
    'https://unpkg.com/-/search?q=react',
  ])('should read no package from %s', (address) => {
    expect(cdnPackage(address)).toBeUndefined();
  });

  it('should take the source of a script and the target of a link, with their lines, and skip comments', async () => {
    expect(
      await pageReferences(
        [
          '<html><head>',
          '<!-- <script src="https://unpkg.com/vue@3"></script>',
          '-->',
          '<link rel="stylesheet"',
          '      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css">',
          "<script data-src='x' src='https://code.jquery.com/jquery-3.7.1.min.js'></script>",
          '<a href="https://unpkg.com/react@18">not loaded</a><img src="https://unpkg.com/vue@3">',
          '<script data-when="{{ 1 if n > 0 }}" src="https://cdn.jsdelivr.net/npm/htmx.org@2.0.0"></script>',
        ].join('\n')
      )
    ).toStrictEqual([
      {
        address: 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
        line: 5,
        stylesheet: true,
      },
      { address: 'https://code.jquery.com/jquery-3.7.1.min.js', line: 6 },
      // A `>` inside a quoted value does not end the tag.
      { address: 'https://cdn.jsdelivr.net/npm/htmx.org@2.0.0', line: 8 },
    ]);
  });

  it('should give the technology of each package a page or a template loads, in the module of its folder', async () => {
    const files: Record<string, string> = {
      'package.json': JSON.stringify({ name: 'site', dependencies: {} }),
      'index.html':
        '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">\n' +
        '<script src="https://ajax.googleapis.com/ajax/libs/angularjs/1.8.2/angular.min.js"></script>',
      'templates/base.jinja2':
        '<!-- <link href="//code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css"> -->\n' +
        '<script src="https://unpkg.com/left-pad@1.3.0/index.js"></script>\n' +
        '<script src="https://unpkg.com/htmx.org@1.9.10"></script>',
      'notes.txt': '<script src="https://cdn.jsdelivr.net/npm/vue@3"></script>',
      'templates/mail.html': '<script src="https://unpkg.com/left-pad@1.3.0/index.js"></script>',
      'tests/data/page.html':
        '<script src="https://code.jquery.com/ui/1.13.2/jquery-ui.min.js"></script>',
    };
    const provider = new FakeProvider({
      paths: {
        '/': ['package.json', 'index.html', 'notes.txt', 'templates/', 'tests/'],
        '/templates': ['base.jinja2', 'mail.html'],
        '/tests': ['data/'],
        '/tests/data': ['page.html'],
      },
      // A test page is left out even where the perimeter enters the folder.
      skipDirs: [],
      files: Object.fromEntries(
        Object.entries(files).map(([name, text]) => [path.join('/', name), text])
      ),
    });
    const result = flatten(await analyser({ provider }), { merge: true });

    expect(result.techs).toContain('bootstrap');
    expect(result.techs).toContain('angularjs');
    expect(result.techs).toContain('htmx');
    expect(result.techs).not.toContain('ionicons');
    expect(result.techs).not.toContain('vue');
    expect(result.techs).not.toContain('jquery-ui');
    // A page whose package gives no technology is no path of the module.
    expect([...result.path]).toContain('/templates/base.jinja2');
    expect([...result.path]).not.toContain('/templates/mail.html');
    expect(
      result
        .toJson('/')
        .evidence.filter((item) => ['bootstrap', 'angularjs'].includes(item.tech))
        .map(({ tech, kind, value, path: where, line }) => [tech, kind, value, where, line])
    ).toStrictEqual([
      ['angularjs', 'package', 'angular', 'index.html', 2],
      ['bootstrap', 'package', 'bootstrap', 'index.html', 1],
    ]);
  });
});

test('uses only loading attributes and cites their own lines', async () => {
  const page = [
    '<script',
    ' src="https://unpkg.com/react@18"></script>',
    '<script data-sample=" src=\'https://unpkg.com/vue@3\'"></script>',
    '<link rel="canonical" href="https://unpkg.com/vue@3">',
    '<link href="//unpkg.com/bootstrap" rel="alternate stylesheet"/>',
  ].join('\n');

  expect(await pageReferences(page)).toStrictEqual([
    { address: 'https://unpkg.com/react@18', line: 2 },
    { address: '//unpkg.com/bootstrap', line: 5, stylesheet: true },
  ]);
});
