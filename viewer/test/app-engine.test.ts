import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  analysisProfileGate, askedWord, askNote, DEFAULT_CHOICE, effortChoiceOptions, engineDirty, engineLabel, engineOptions,
  engineProfileOptions, harnessInstallOptions, hasKey, isLocalHarness, keyHelp, lastQuestion, mcpFacts, modelChoiceOptions, needsEndpoint,
  NEW_PROFILE, NO_ENGINE, protocolOptions, responseAgent, responseStreamStatus, selectedAnalysisProfile, toolUse,
} from '../app/engine.ts';

const context = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'r1' };

test('the engines are in words, after the choice of none; only an endpoint has a key, whose help says if it is there', () => {
  assert.deepEqual(engineOptions(['claude_code', 'altro']), [
    { value: NO_ENGINE, label: 'Nessuno' }, { value: 'claude_code', label: 'Claude Code' }, { value: 'altro', label: 'altro' },
  ]);
  assert.deepEqual(engineOptions(), [{ value: NO_ENGINE, label: 'Nessuno' }]);
  assert.deepEqual(['remote', 'claude_code', null, undefined].map(needsEndpoint), [true, false, false, false]);
  assert.deepEqual([hasKey({ api_key: 'set' }), hasKey({ api_key: 'missing' }), hasKey(undefined)], [true, false, false]);
  assert.equal(keyHelp({ api_key: 'set' }), 'Chiave impostata: lasciare vuoto per tenerla.');
  assert.equal(keyHelp(undefined), 'Va nel deposito delle credenziali del sistema.');
  assert.deepEqual([engineLabel('claude_code'), engineLabel('remote'), engineLabel(null), engineLabel(NO_ENGINE)], [
    'Claude Code', 'Servizio API', 'Non scelto', 'Non scelto',
  ]);
  const saved = { engine: 'remote', engines: ['remote', 'claude_code'], api_key: 'set' as const, base_url: 'https://api.test/v1', model: 'm' };
  assert.equal(engineDirty(saved, { engine: 'remote', base_url: ' https://api.test/v1 ', model: 'm', api_key: '' }), false);
  assert.equal(engineDirty(saved, { engine: 'claude_code', base_url: 'https://api.test/v1', model: 'm', api_key: '' }), true);
  assert.equal(engineDirty(saved, { engine: 'remote', base_url: 'https://api.test/v1', model: 'm', api_key: 'nuova' }), true);
});

test('how a question goes is in words, and why another cannot be asked', () => {
  assert.deepEqual(['running', 'done', 'failed', 'cancelled', 'no_engine', 'altro'].map(askedWord),
    ['in corso', 'conclusa', 'non riuscita', 'interrotta', 'senza motore', 'altro']);
  const ready = { context, engine: { engine: 'claude_code', engines: ['claude_code'] } };
  assert.equal(askNote({ server: ready, asked: [] }), '');
  assert.equal(askNote({ server: ready, asked: [], question: '   ' }), 'Scrivi una domanda.');
  assert.equal(askNote({ server: ready, asked: [], question: 'Dove?' }), '');
  assert.equal(askNote({ server: { context }, asked: [] }), 'Scegli e salva prima un motore.');
  assert.equal(askNote({ server: null, asked: [] }), 'Seleziona prima una repository.');
  assert.equal(askNote({ server: { ...ready, asked: { state: 'running' } }, asked: [] }), 'Il motore sta rispondendo.');
  assert.equal(askNote({ server: ready, asked: [{ run: 'r', question: 'q', state: 'running', text: '', tools: [], cause: null }] }), 'Il motore sta rispondendo.');
});

test('the last question is said with its state and its cause, and not at all when there was none', () => {
  assert.deepEqual([lastQuestion(undefined), lastQuestion({ state: 'idle', question: '' })], ['', '']);
  assert.equal(lastQuestion({ state: 'running', question: 'Dove?' }), 'Ultima domanda: Dove? · in corso');
  assert.equal(lastQuestion({ state: 'failed', question: 'Dove?', cause: 'caduto' }), 'Ultima domanda: Dove? · non riuscita · caduto');
});

test('a tool is its name and what it was given; the server is its command and how its packages are', () => {
  assert.deepEqual(toolUse('leggi {"path": "a b.ts"}'), { name: 'leggi', value: '{"path": "a b.ts"}', code: true });
  assert.deepEqual(toolUse('mappa'), { name: 'mappa', value: '', code: true });
  assert.equal(mcpFacts({ mcp: null }), null);
  const mcp = { command: 'uv', args: ['run', 'mcp_server.py'] };
  assert.deepEqual(mcpFacts({ mcp, mcp_ready: 'ready' }), [
    { name: 'Comando', value: 'uv run mcp_server.py', code: true }, { name: 'Pacchetti del server', value: 'pronti' },
  ]);
  assert.deepEqual(['not ready: timeout', 'not prepared', undefined].map(mcp_ready => mcpFacts({ mcp, mcp_ready })![1].value), ['non pronti: timeout', 'non preparati', '']);
});

test('Vago installations, Mukade models, remote protocol and efforts are mapped cleanly', () => {
  assert.deepEqual(['remote', 'claude_code', 'codex', null].map(needsEndpoint), [true, false, false, false]);
  assert.deepEqual(['remote', 'claude_code', 'codex', NO_ENGINE, null].map(isLocalHarness), [false, true, true, false, false]);
  assert.equal(protocolOptions().length, 3);
  const harnesses = {
    available: true, vago: '/tools/vago', error: null,
    installations: [
      { target: 'claude_code@native', harness: 'claude_code', display: 'Claude Code', name: 'claude_code@native', kind: 'system', bundled: false, status: 'ok', active: true, version: '2.1.340', executable: '/bin/claude', home: '/h', selectable: true },
      { target: 'claude_code@vscode', harness: 'claude_code', display: 'Claude Code', name: 'claude_code@vscode', kind: 'system', bundled: true, status: 'ok', active: false, version: '2.1.330', executable: '/vs/claude', home: '/h', selectable: false },
    ],
  };
  assert.deepEqual(harnessInstallOptions(harnesses, 'claude_code'), [
    { value: DEFAULT_CHOICE, label: 'Predefinita di sistema' },
    { value: 'claude_code@native', label: 'claude_code@native · 2.1.340' },
  ]);
  assert.deepEqual(harnessInstallOptions(harnesses, 'claude_code', 'claude_code@gone'), [
    { value: DEFAULT_CHOICE, label: 'Predefinita di sistema' },
    { value: 'claude_code@native', label: 'claude_code@native · 2.1.340' },
    { value: 'claude_code@gone', label: 'claude_code@gone (non trovata)' },
  ]);
  assert.deepEqual(harnessInstallOptions(null, 'claude_code', 'claude_code@portable'), [
    { value: DEFAULT_CHOICE, label: 'Predefinita di sistema' },
    { value: 'claude_code@portable', label: 'claude_code@portable' },
  ]);
  assert.deepEqual(harnessInstallOptions(harnesses, null), [{ value: DEFAULT_CHOICE, label: 'Predefinita di sistema' }]);
  assert.deepEqual(engineOptions(['codex'], 'claude_code').at(-1), { value: 'claude_code', label: 'Claude Code' });
  const models = {
    ok: true, harness: 'claude_code', source: 'catalog', note: null, error: null,
    models: [
      { spec: 'sonnet', name: 'Sonnet', efforts: ['low', 'high'], hidden: false },
      { spec: 'sonnet', name: 'Dup', efforts: ['low'], hidden: false },
      { spec: '  ', name: 'Blank', efforts: [], hidden: false },
      { spec: 'old', name: 'Old', efforts: [], hidden: true },
    ],
  };
  assert.deepEqual(modelChoiceOptions(models, 'claude_code'), [
    { value: 'sonnet', label: 'Sonnet (sonnet)' },
  ]);
  assert.deepEqual(modelChoiceOptions(models, null), []);
  assert.deepEqual(effortChoiceOptions(models, null, ''), []);
  assert.deepEqual(effortChoiceOptions(models, 'claude_code', 'old'), [{ value: DEFAULT_CHOICE, label: 'Predefinito' }]);  // the field is always there
  assert.deepEqual(effortChoiceOptions(models, 'claude_code', 'sonnet'), [
    { value: DEFAULT_CHOICE, label: 'Predefinito' },
    { value: 'low', label: 'low' },
    { value: 'high', label: 'high' },
  ]);
  assert.deepEqual(effortChoiceOptions(models, 'claude_code', 'sonnet', 'xhigh'), [
    { value: DEFAULT_CHOICE, label: 'Predefinito' },
    { value: 'low', label: 'low' },
    { value: 'high', label: 'high' },
    { value: 'xhigh', label: 'xhigh' },
  ]);
  assert.deepEqual(effortChoiceOptions(null, 'claude_code', '', 'high'), [
    { value: DEFAULT_CHOICE, label: 'Predefinito' },
    { value: 'high', label: 'high' },
  ]);
  assert.ok(effortChoiceOptions(null, 'remote', '').length > 1);
  assert.equal(engineDirty(
    { engine: 'remote', engines: ['remote'], base_url: 'https://api.test/v1', model: 'm', protocol: 'openai-chat' },
    { engine: 'remote', base_url: 'https://api.test/v1', model: 'm', protocol: '', api_key: '' },
  ), false);
  assert.equal(engineDirty(
    { engine: 'claude_code', engines: ['claude_code'], harness_exe: '/a/claude' },
    { engine: 'claude_code', harness_exe: '/b/claude', api_key: '' },
  ), true);
  assert.deepEqual(['running', 'cancelled', 'done', 'failed', 'no_engine', 'other'].map(responseStreamStatus), [
    'streaming', 'stopped', 'done', 'failed', 'failed', 'failed',
  ]);
  assert.deepEqual([responseAgent('claude_code'), responseAgent(null), responseAgent(NO_ENGINE), responseAgent('custom')], [
    { id: 'claude_code', name: 'Claude Code' },
    { id: 'motore', name: 'Motore' },
    { id: 'motore', name: 'Motore' },
    { id: 'custom', name: 'custom' },
  ]);
});

test('multiple AI profiles list saved, Mukade and Vago entries and gate pre-analysis selection cleanly', () => {
  const profiles = [
    { id: 'openai-work', label: 'OpenAI Lavoro', source: 'saved' as const, engine: 'remote', base_url: 'https://api.openai.com/v1', model: 'gpt-5.4', api_key: 'set' },
    { id: 'mukade-janura', label: 'janura · qwen3', source: 'mukade' as const, engine: 'remote', endpoint: 'janura', model: 'qwen3' },
    { id: 'vago-codex', label: 'Codex', source: 'vago' as const, engine: 'codex', harness_target: 'codex@native' },
  ];
  assert.deepEqual(engineProfileOptions(profiles, true), [
    { value: 'openai-work', label: 'OpenAI Lavoro' },
    { value: 'mukade-janura', label: 'janura · qwen3 · Mukade' },
    { value: 'vago-codex', label: 'Codex · locale' },
    { value: NEW_PROFILE, label: '+ Nuovo profilo…' },
  ]);
  assert.equal(engineProfileOptions(profiles, false).length, 3);
  assert.equal(analysisProfileGate({ server: { engine: { engine: null, engines: ['remote'], profiles: [] } } }), 'configure');
  assert.equal(analysisProfileGate({ server: { engine: { engine: null, engines: ['remote', 'codex'], profiles, active_profile: null } } }), 'choose');
  assert.equal(analysisProfileGate({
    server: { engine: { engine: null, engines: ['remote', 'codex'], profiles, active_profile: null } },
    analysisProfile: 'vago-codex',
  }), 'ready');
  assert.equal(selectedAnalysisProfile({
    server: { engine: { engine: 'remote', engines: ['remote'], profiles, active_profile: 'openai-work' } },
    analysisProfile: '',
  }), 'openai-work');
});
