// Prova lo script del giro senza agenti veri: agent() risponde con uscite finte, e ogni caso controlla il rapporto.
// Controlla anche che ciò che lo script dà all'aggiornatore entri nel registro («registro.py applica», in memoria).
//
//   node docs/plans/prodotto-minimo/ciclo/prova.mjs
//
// Non tocca il repository, il registro su disco, la rete o Ethel.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const QUI = dirname(fileURLToPath(import.meta.url))
process.env.PYTHONDONTWRITEBYTECODE = '1' // i comandi Python di questa prova non lasciano file nel repository
const sorgente = readFileSync(join(QUI, 'giro.js'), 'utf8').replace('export const meta', 'const meta')
const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
const giro = new AsyncFunction('args', 'agent', 'pipeline', 'parallel', 'phase', 'log', sorgente)

// Le tre parti dell'ambiente Workflow che lo script usa, come le descrive la sua guida.
async function pipeline(items, ...stadi) {
  return Promise.all(
    items.map(async (item, i) => {
      let r = item
      try {
        for (const stadio of stadi) r = await stadio(r, item, i)
      } catch {
        return null
      }
      return r
    }),
  )
}

// Un controllo di schema ridotto: tipi, campi obbligatori, valori ammessi.
function difettiSchema(schema, valore, dove = 'uscita') {
  if (schema.enum) return schema.enum.includes(valore) ? [] : [`${dove}: «${valore}» non è fra ${schema.enum.join(', ')}`]
  if (schema.type === 'object') {
    if (valore === null || typeof valore !== 'object') return [`${dove}: serve un oggetto`]
    return schema.required.flatMap((k) =>
      k in valore ? difettiSchema(schema.properties[k], valore[k], `${dove}.${k}`) : [`${dove}.${k}: manca`],
    )
  }
  if (schema.type === 'array') {
    return Array.isArray(valore) ? valore.flatMap((v, i) => difettiSchema(schema.items, v, `${dove}[${i}]`)) : [`${dove}: serve un elenco`]
  }
  const tipo = { string: 'string', integer: 'number', boolean: 'boolean' }[schema.type]
  return typeof valore === tipo ? [] : [`${dove}: serve ${schema.type}`]
}

// Lancia lo script con risposte finte: «risposte» mappa l'etichetta dell'agente (o il suo prefisso) a un'uscita
// o a una funzione degli ingressi. Restituisce il rapporto e le chiamate fatte.
async function lancia(args, risposte) {
  const chiamate = []
  const agent = async (prompt, opzioni) => {
    const ingressi = JSON.parse(prompt.slice(prompt.indexOf('<ingressi>') + 10, prompt.indexOf('</ingressi>')))
    chiamate.push({ etichetta: opzioni.label, ingressi, isolato: opzioni.isolation === 'worktree' })
    const chiave = opzioni.label in risposte ? opzioni.label : opzioni.label.split(':')[0]
    assert.ok(chiave in risposte, `agente non previsto dal caso: ${opzioni.label}`)
    const uscita = typeof risposte[chiave] === 'function' ? risposte[chiave](ingressi, opzioni.label) : risposte[chiave]
    if (uscita !== null) assert.deepEqual(difettiSchema(opzioni.schema, uscita, opzioni.label), [])
    return uscita
  }
  const rapporto = await giro(args, agent, pipeline, null, () => {}, () => {})
  return { rapporto, chiamate, etichette: chiamate.map((c) => c.etichetta) }
}

// ───────────── Uscite finte ─────────────
const voce = (codice, altro = {}) => ({
  codice, n: '1', wave: 'W1', area: `area-${codice}`, funzione: 'correzione', corsa: 'no', stato: 'da-fare', titolo: codice,
  mvp: true, madre: '', attende: '', attende_testo: '', comando: '', decisioni_aperte: [], criteri: 2, aperti: 2, da_ci: 0,
  da_corsa: 0, tentativi: 0, ...altro,
})
const apri = (altro = {}) => {
  const a = {
    fermo: '', radice: '/repo', ramo: 'ramo-di-lavoro', testa: 'aaa1111', testa_pubblicata: 'aaa1111', ci: 'verde', ci_dettaglio: '',
    non_pubblicati: 0, da_develop: 0, pr: 'https://example.invalid/pr/1', oggi: '2026-12-21', giro: 1, riparazioni: 0, pronte: [],
    attendono: [], ferme: [], wave_chiuse: [], cancelli_pronti: [], cancelli_attesi: [], sconosciuti: [], avvisi: [], ...altro,
  }
  return { aperte: a.pronte.length + a.attendono.length, pronte_totali: a.pronte.length, ...a }
}
const criteri = (...stati) => stati.map((stato, i) => ({ n: i + 1, testo: `criterio ${i + 1}`, stato, prova: stato === 'aperto' ? '' : 'tests/x.py:1' }))
const esito = (codice, altro = {}) => ({
  codice, esito: 'consegnata', sintesi: `fatto ${codice}`, cartella: `/wt/${codice}`, commit: ['c0ffee1'],
  criteri: criteri('provato', 'provato'), attende: { che: '', testo: '', opzioni: [], consigliata: '' }, comando_corsa: '',
  causa: '', rilievi: [], non_verificato: [], ...altro,
})
const revisione = (ingressi, altro = {}) => ({
  codice: ingressi.attivita.codice, verdetto: 'approva', difetti: [], criteri: ingressi.criteri, rilievi: [], non_verificato: [], ...altro,
})
const unisci = (ingressi) => ({ uniti: ingressi.rami.map((r) => r.codice), esclusi: [], testa: 'bbb2222' })
const aggiorna = (ingressi) => ({
  commit: 'ddd4444', aggiornate: [...ingressi.esiti, ...ingressi.chiusure].map((e) => e.codice), nuove: [], decisioni_nuove: [],
  rilievi: ingressi.rilievi.map((r, i) => ({ id: `R-000${i + 1}`, classe: r.classe, destinazione: 'parcheggio' })), avvisi: [],
})
const controlloOk = { ok: true, difetti: [], non_verificato: [] }
const pubblica = (ingressi) => ({ push: 'eee5555', pr: ingressi.pr, errore: '' })
const ethel = { disponibile: false, manca_carico: false, allineate: [], create: [], da_confermare: [], annulla: [], errori: [] }
const annulla = { annullato: true, commit: ['fff6666'], errore: '' }
const base = { rivedi: revisione, unisci, aggiorna, 'aggiorna:annulla': annulla, controlla: controlloOk, pubblica, ethel }
const correggi = { verdetto: 'correggi', difetti: [{ gravita: 'blocca', testo: 'manca il test', dove: 'tests/', regola: 'AGENTS.md' }] }
const chiamata = (prova, etichetta) => prova.chiamate.find((c) => c.etichetta === etichetta)
// Applica al registro vero, in memoria, un oggetto del giro e restituisce lo stato delle attività nominate.
function applicaInMemoria(oggetto, codici, prepara = '') {
  const cartella = mkdtempSync(join(tmpdir(), 'giro-'))
  try {
    writeFileSync(join(cartella, 'giro.json'), JSON.stringify(oggetto))
    const python = `import json, sys, registro\nr = json.loads(registro.REGISTRO.read_text(encoding="utf-8"))\nv = {a["codice"]: a for a in r["attivita"]}\n${prepara}\nresta = registro.applica(r, json.load(open(sys.argv[1])))\nprint(json.dumps({"resta": resta, "stati": [v[c]["stato"] for c in sys.argv[2:]], "note": [v[c]["nota"] for c in sys.argv[2:]], "difetti": registro.difetti(r)}))`
    return JSON.parse(execFileSync('python3', ['-c', python, join(cartella, 'giro.json'), ...codici], { cwd: QUI, encoding: 'utf8' }))
  } finally {
    rmSync(cartella, { recursive: true })
  }
}
const stati = (rapporto) => Object.fromEntries(rapporto.esiti.map((e) => [e.codice, e.stato]))
const perAggiornatore = (prova) => prova.chiamate.find((c) => c.etichetta === 'aggiorna').ingressi

const casi = {
  async 'prova a secco sul registro vero: dice il lotto e non chiama agenti'() {
    const frontiera = JSON.parse(execFileSync('python3', [join(QUI, 'registro.py'), 'frontiera', '--pronte', '12', 'mvp'], { encoding: 'utf8' }))
    const apertura = { ...apri(), ...frontiera }
    const p = await lancia({ modo: 'prova', apertura }, {})
    assert.equal(p.rapporto.prossimo, 'prova')
    assert.equal(p.rapporto.lotto.length, 3)
    assert.equal(new Set(apertura.pronte.filter((t) => p.rapporto.lotto.includes(t.codice)).map((t) => t.area)).size, 3)
    assert.deepEqual(p.etichette, [])
    return `lotto ${p.rapporto.lotto.join(', ')}; rimandate ${p.rapporto.rimandate.length}`
  },

  async 'giro normale: fatta, attesa di Verify, attesa di una decisione, e il registro lo accetta'() {
    const pronte = [voce('D18.1'), voce('D02.1', { area: 'area-D18.1' }), voce('D28.1'), voce('D01.1')]
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte }),
      esegui: (i) =>
        ({
          'D18.1': esito('D18.1', { rilievi: [{ tipo: 'lacuna', testo: 'x', prova: 'y', dove: 'z', casi: 1, blocca_cancello: false, proposta: '' }] }),
          'D28.1': esito('D28.1', { criteri: criteri('provato', 'da-ci') }),
          'D01.1': esito('D01.1', { esito: 'attende', commit: [], criteri: criteri('aperto', 'aperto'), attende: { che: 'decisione', testo: 'A o B?', opzioni: [{ nome: 'A', conseguenza: 'a' }], consigliata: 'A' } }),
        })[i.attivita.codice],
    })
    assert.deepEqual(stati(p.rapporto), { 'D18.1': 'fatta', 'D28.1': 'attende', 'D01.1': 'attende' })
    assert.deepEqual(p.rapporto.rimandate, [{ codice: 'D02.1', motivo: 'stessa area' }])
    assert.equal(p.rapporto.prossimo, 'attende-ci')
    assert.equal(p.rapporto.poi, 'altro-giro')
    assert.deepEqual(p.rapporto.attendono_proprietario.map((x) => [x.codice, x.che]), [['D01.1', 'decisione']])
    assert.deepEqual(p.etichette.filter((e) => !e.includes(':')), ['apertura', 'unisci', 'aggiorna', 'controlla', 'pubblica', 'ethel'])
    assert.ok(p.chiamate.filter((c) => c.etichetta.startsWith('esegui:')).every((c) => c.isolato))
    assert.deepEqual(p.etichette.filter((e) => e.startsWith('rivedi:')).sort(), ['rivedi:D18.1', 'rivedi:D28.1'])
    const scritto = perAggiornatore(p)
    assert.equal(scritto.rilievi[0].classe, 'lacuna')
    // Lo stesso oggetto deve entrare nel registro vero, su tre attività pronte davvero.
    const vere = JSON.parse(execFileSync('python3', [join(QUI, 'registro.py'), 'frontiera', '--pronte', '3', 'mvp'], { encoding: 'utf8' })).pronte
    const finti = ['D18.1', 'D28.1', 'D01.1']
    const adattato = JSON.parse(JSON.stringify(scritto), (k, v) => (typeof v === 'string' && finti.includes(v) ? vere[finti.indexOf(v)].codice : v))
    for (const e of adattato.esiti) e.criteri = e.criteri.slice(0, vere.find((t) => t.codice === e.codice).criteri)
    const uscita = applicaInMemoria(adattato, vere.map((t) => t.codice))
    assert.equal(uscita.resta.length, 1) // il rilievo nuovo aspetta la sua destinazione
    assert.equal(uscita.stati.filter((x) => x === 'attende').length, 2)
    return 'tre attività, due rami uniti, un rilievo, registro aggiornato in memoria'
  },

  async 'il revisore chiede una correzione: una sola, nel worktree dell’attività'() {
    let passaggi = 0
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte: [voce('D04.3')] }),
      esegui: esito('D04.3'),
      correggi: esito('D04.3', { commit: ['c0ffee1', 'c0ffee2'] }),
      rivedi: (i) => (passaggi++ === 0 ? revisione(i, correggi) : revisione(i)),
    })
    assert.deepEqual(p.etichette.slice(1, 5), ['esegui:D04.3', 'rivedi:D04.3', 'correggi:D04.3', 'rivedi:D04.3'])
    assert.equal(stati(p.rapporto)['D04.3'], 'fatta')
    assert.deepEqual(p.rapporto.chiuse_ora, ['D04.3'])
    const correzione = chiamata(p, 'correggi:D04.3')
    assert.deepEqual([correzione.isolato, correzione.ingressi.cartella, correzione.ingressi.ramo], [true, '/wt/D04.3', 'giro/D04.3'])
    return 'esegui, rivedi, correggi, rivedi, fatta'
  },

  async 'il revisore respinge: bloccata, il ramo resta fuori e nulla si unisce'() {
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte: [voce('D04.3')] }),
      esegui: esito('D04.3'),
      rivedi: (i) => revisione(i, { verdetto: 'respingi', difetti: [{ gravita: 'blocca', testo: 'regola nata su un solo progetto', dove: 'daodan/x.py', regola: 'Niente overfitting' }] }),
    })
    assert.equal(stati(p.rapporto)['D04.3'], 'bloccata')
    const unione = p.chiamate.find((c) => c.etichetta === 'unisci').ingressi
    assert.deepEqual([unione.rami.length, unione.esclusi.length], [0, 1])
    assert.deepEqual(perAggiornatore(p).esiti[0].prove, [])
    assert.equal(p.rapporto.attendono_proprietario[0].che, 'blocco')
    return 'bloccata con la causa del revisore'
  },

  async 'Verify rosso: il giro fa solo la riparazione, e dopo due giri si ferma'() {
    const pronte = [voce('D04.3')]
    const p = await lancia({}, { ...base, apertura: apri({ ci: 'rossa', ci_dettaglio: 'linux: npm test', pronte }), esegui: esito('riparazione-ci') })
    assert.deepEqual(p.etichette, ['apertura', 'esegui:riparazione-ci', 'rivedi:riparazione-ci', 'unisci', 'aggiorna', 'controlla', 'pubblica'])
    assert.deepEqual(perAggiornatore(p).riparazione, { sintesi: 'fatto riparazione-ci', unita: true })
    assert.deepEqual(perAggiornatore(p).esiti, [])
    assert.equal(p.rapporto.prossimo, 'attende-ci')
    const fermo = await lancia({}, { apertura: apri({ ci: 'rossa', riparazioni: 2, pronte }) })
    assert.equal(fermo.rapporto.prossimo, 'fermo')
    assert.deepEqual(fermo.etichette, ['apertura'])
    return 'una riparazione, poi fermo al terzo rosso'
  },

  async 'Verify in corso: il giro non parte'() {
    const p = await lancia({}, { apertura: apri({ ci: 'in-corso', pronte: [voce('D04.3')] }) })
    assert.equal(p.rapporto.prossimo, 'attende-ci')
    assert.deepEqual(p.etichette, ['apertura'])
    return 'solo l’apertura'
  },

  async 'un’attesa di Verify finisce: l’attività si chiude senza esecutore'() {
    const attendono = [
      voce('D28.1', { stato: 'attende', attende: 'ci', aperti: 0, da_ci: 1 }),
      voce('D07.3', { stato: 'attende', attende: 'ci', aperti: 0, da_ci: 1, da_corsa: 1, comando: 'modal run x' }),
      voce('D07.4', { stato: 'attende', attende: 'corsa', aperti: 0, da_corsa: 1, comando: 'modal run y' }),
    ]
    const p = await lancia({ corse: [{ codici: ['D07.4'], esito: 'verde', comando: 'modal run y', riferimento: 'https://example.invalid/corsa/9' }] }, { ...base, apertura: apri({ attendono }) })
    const chiusure = Object.fromEntries(perAggiornatore(p).chiusure.map((c) => [c.codice, c]))
    assert.equal(chiusure['D28.1'].stato_nuovo, 'fatta')
    assert.deepEqual([chiusure['D07.3'].stato_nuovo, chiusure['D07.3'].attende.che], ['attende', 'corsa'])
    assert.deepEqual([chiusure['D07.4'].stato_nuovo, chiusure['D07.4'].prove[0].prova], ['fatta', 'https://example.invalid/corsa/9'])
    assert.ok(!p.etichette.some((e) => e.startsWith('esegui:')))
    assert.deepEqual(p.rapporto.chiuse_ora.sort(), ['D07.4', 'D28.1'])
    // Con un commit non ancora pubblicato Verify non dice nulla su quel commit: l'attesa resta.
    const sporco = await lancia({}, { ...base, apertura: apri({ attendono: attendono.slice(0, 1), non_pubblicati: 1 }) })
    assert.deepEqual(sporco.rapporto.chiusure, [])
    assert.deepEqual(sporco.etichette, ['apertura', 'pubblica'])
    return 'due chiuse, una passa dall’attesa di Verify a quella della corsa'
  },

  async 'una corsa rossa rimanda l’attività all’esecutore'() {
    const attendono = [voce('D07.4', { stato: 'attende', attende: 'corsa', aperti: 0, da_corsa: 1 })]
    const corse = [{ codici: ['D07.4'], esito: 'rossa', comando: 'modal run y', riferimento: 'log' }]
    const p = await lancia({ corse }, { ...base, apertura: apri({ attendono }), esegui: esito('D07.4', { criteri: criteri('provato', 'da-corsa'), comando_corsa: 'modal run y' }) })
    assert.equal(p.chiamate.find((c) => c.etichetta === 'esegui:D07.4').ingressi.corsa.esito, 'rossa')
    assert.equal(stati(p.rapporto)['D07.4'], 'attende')
    assert.deepEqual(p.rapporto.attendono_proprietario.map((x) => [x.che, x.comando]), [['corsa', 'modal run y']])
    return 'rieseguita, di nuovo in attesa della corsa'
  },

  async 'decisioni, blocchi e tentativi: chi aspetta il proprietario non parte'() {
    const attendono = [
      voce('D07.6', { decisioni_aperte: ['DR-D1'] }),
      voce('D04.8', { stato: 'attende', attende: 'decisione', attende_testo: 'Cinque domande' }),
      voce('D09.2', { stato: 'bloccata' }),
    ]
    const pronte = [voce('D05.2', { stato: 'in-corso', tentativi: 3 })]
    const p = await lancia({}, { apertura: apri({ pronte, attendono }) })
    assert.deepEqual(p.etichette, ['apertura'])
    assert.equal(p.rapporto.prossimo, 'attende-proprietario')
    assert.deepEqual(p.rapporto.aspettano.map((x) => x.che).sort(), ['blocco', 'blocco', 'decisione', 'decisione'])
    // Con la risposta e con «solo» ripartono.
    const risposte = [{ per: 'DR-D1', testo: 'basta verificare', fonte: 'messaggio' }]
    const q = await lancia({ solo: ['D07.6', 'D09.2', 'D05.2'], risposte }, { ...base, apertura: apri({ pronte, attendono }), esegui: (i) => esito(i.attivita.codice) })
    assert.deepEqual(q.rapporto.lotto.sort(), ['D05.2', 'D07.6', 'D09.2'])
    assert.deepEqual(q.chiamate.find((c) => c.etichetta === 'esegui:D07.6').ingressi.risposte, risposte)
    return 'quattro attese, poi tre ripartite con risposta e «solo»'
  },

  async 'il controllo del registro non passa: una correzione, poi fermo senza push'() {
    const p = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D04.3')] }), esegui: esito('D04.3'), controlla: { ok: false, difetti: [{ testo: 'stato diverso', dove: 'registro.json' }], non_verificato: [] } })
    assert.deepEqual(p.etichette.slice(-5), ['aggiorna', 'controlla', 'aggiorna:correzione', 'controlla', 'aggiorna:annulla'])
    assert.equal(p.rapporto.prossimo, 'fermo')
    assert.equal(p.rapporto.push, '')
    assert.match(p.rapporto.motivo, /annullato con un commit/)
    assert.equal(chiamata(p, 'aggiorna:annulla').ingressi.testa, 'bbb2222')
    // Se l'annullamento non riesce il rapporto dice di non rilanciare; un controllore muto si richiama una volta.
    const resta = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D04.3')] }), esegui: esito('D04.3'), controlla: null, 'aggiorna:annulla': { annullato: false, commit: [], errore: 'conflitto' } })
    assert.deepEqual(resta.etichette.slice(-4), ['aggiorna', 'controlla', 'controlla', 'aggiorna:annulla'])
    assert.match(resta.rapporto.motivo, /Il controllore non ha risposto.*Non rilanciare/)
    return 'fermo, registro annullato, nulla pubblicato'
  },

  async 'criteri mancanti o un ramo non unito: l’attività resta in corso'() {
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte: [voce('D04.3', { criteri: 3, aperti: 3 }), voce('D05.2')] }),
      esegui: (i) => esito(i.attivita.codice),
      unisci: (i) => ({ uniti: ['D04.3'], esclusi: [{ codice: 'D05.2', motivo: 'conflitto', file: ['daodan/x.py'] }], testa: 'bbb2222' }),
    })
    assert.deepEqual(stati(p.rapporto), { 'D04.3': 'in-corso', 'D05.2': 'in-corso' })
    assert.equal(p.rapporto.poi, 'altro-giro')
    return 'due in corso, con la causa'
  },

  async 'un agente che non risponde non scrive stati inventati'() {
    const p = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D04.3'), voce('D05.2')] }), esegui: (i) => (i.attivita.codice === 'D04.3' ? null : esito('D05.2')), rivedi: null })
    assert.deepEqual(stati(p.rapporto), { 'D04.3': 'invariata', 'D05.2': 'in-corso' })
    assert.ok(!p.etichette.includes('unisci') || p.chiamate.find((c) => c.etichetta === 'unisci').ingressi.rami.length === 0)
    return 'una invariata, una in corso senza unione'
  },

  async 'cancello di una wave, perimetro chiuso e riallineamento di Ethel'() {
    const giudizio = { wave: 'W0', passato: false, parti: [{ testo: 'release', stato: 'da-corsa', prova: '' }], comando_corsa: 'modal run z', attivita_aperte: [], rilievi: [], domande: [], non_verificato: [] }
    const p = await lancia({ modo: 'cancello', wave: 'W0' }, { ...base, apertura: apri(), cancello: giudizio })
    assert.deepEqual(p.etichette, ['apertura', 'cancello:W0', 'aggiorna', 'controlla', 'pubblica'])
    assert.equal(p.rapporto.prossimo, 'fine-cancello')
    assert.equal((await lancia({ modo: 'cancello' }, { apertura: apri() })).rapporto.prossimo, 'fermo')
    const chiuso = await lancia({}, { apertura: apri({ aperte: 9, cancelli_pronti: ['W1'], wave_chiuse: [{ wave: 'W2', aspetta: ['W1'] }] }) })
    assert.deepEqual([chiuso.rapporto.prossimo, chiuso.rapporto.cancelli_pronti], ['cancello', ['W1']])
    const atteso = await lancia({}, { apertura: apri({ aperte: 9, cancelli_attesi: [{ wave: 'W1', comando: 'modal run z' }] }) })
    assert.deepEqual([atteso.rapporto.prossimo, atteso.rapporto.attendono_proprietario], ['attende-proprietario', [{ codice: 'cancello:W1', che: 'corsa', testo: 'Il cancello è stato giudicato e non è passato', comando: 'modal run z' }]])
    assert.equal((await lancia({}, { apertura: apri() })).rapporto.prossimo, 'fine')
    const fuori = await lancia({ wave: 'W3' }, { apertura: apri({ aperte: 4, ferme: [{ codice: 'D07.2', aspetta: ['D28.2'] }] }) })
    assert.equal(fuori.rapporto.prossimo, 'attende-dipendenze')
    const tutto = await lancia({ modo: 'ethel' }, { apertura: apri({ ci: 'in-corso' }), ethel })
    assert.deepEqual([tutto.rapporto.prossimo, tutto.chiamate[1].ingressi.tutto], ['fine-ethel', true])
    // Con «solo» Ethel riceve le voci nominate, e solo lì vale il sì del proprietario.
    const alcune = await lancia({ modo: 'ethel', solo: ['D01.1'], confermato: true }, { apertura: apri(), ethel })
    assert.deepEqual(alcune.chiamate[1].ingressi, { tutto: false, codici: ['D01.1'], confermato: true, pr: 'https://example.invalid/pr/1', giro: 1 })
    return 'cancello giudicato, wave da giudicare, corsa del cancello attesa, perimetro finito, dipendenze fuori, Ethel'
  },

  async 'una frontiera copiata male ferma il giro'() {
    const p = await lancia({}, { apertura: { ...apri({ pronte: [voce('D04.3')] }), pronte_totali: 5 } })
    assert.equal(p.rapporto.prossimo, 'fermo')
    return 'fermo'
  },

  async 'argomenti sbagliati o nomi sconosciuti fermano il giro prima di ogni agente'() {
    const sbagliati = [
      { modo: 'dry-run' },
      { risposte: [{ per: 'DR-D7' }] },
      { corse: [{ codici: ['D07.3'], esito: 'verde' }] },
      { parcheggia: [{ codice: 'D04.9' }] },
    ]
    for (const args of sbagliati) {
      const p = await lancia(args, {})
      assert.deepEqual([p.rapporto.prossimo, p.etichette], ['fermo', []], JSON.stringify(args))
    }
    const ignoto = await lancia({ wave: 'w2' }, { apertura: apri({ sconosciuti: ['w2'] }) })
    assert.match(ignoto.rapporto.motivo, /non conosce: w2/)
    for (const ramo of ['develop', 'giro/D04.3', 'worktree-wf_1-2']) {
      const p = await lancia({}, { apertura: apri({ ramo, pronte: [voce('D04.3')] }) })
      assert.deepEqual([p.rapporto.prossimo, p.etichette], ['fermo', ['apertura']], ramo)
    }
    const nomi = await lancia({ modo: 'prova', risposte: [{ per: 'D04.8', testo: 'sì', fonte: 'messaggio' }], parcheggia: [{ codice: 'D05.2', causa: 'esce' }] }, { apertura: apri() })
    assert.deepEqual(chiamata(nomi, 'apertura').ingressi.nomi, ['D04.8', 'D05.2'])
    return 'modo, risposta, corsa, parcheggio, wave, ramo'
  },

  async 'una correzione senza commit nuovi non perde il ramo, e un correttore muto non blocca'() {
    let passaggi = 0
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte: [voce('D04.3')] }),
      esegui: esito('D04.3'),
      correggi: esito('D04.3', { esito: 'nulla', commit: [], cartella: '' }),
      rivedi: (i) => (passaggi++ === 0 ? revisione(i, correggi) : revisione(i)),
    })
    assert.deepEqual(chiamata(p, 'unisci').ingressi.rami, [{ codice: 'D04.3', ramo: 'giro/D04.3', cartella: '/wt/D04.3' }])
    assert.deepEqual([stati(p.rapporto)['D04.3'], perAggiornatore(p).esiti[0].prove], ['fatta', ['c0ffee1']])
    const muto = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D04.3')] }), esegui: esito('D04.3'), correggi: null, rivedi: (i) => revisione(i, correggi) })
    assert.equal(stati(muto.rapporto)['D04.3'], 'in-corso')
    assert.deepEqual(chiamata(muto, 'unisci').ingressi.esclusi.map((x) => x.ramo), ['giro/D04.3'])
    assert.equal(muto.rapporto.poi, 'altro-giro')
    // Il nome del ramo non viene dall'esecutore: ciò che scrive in «cartella» resta un dato.
    const strano = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D04.3')] }), esegui: esito('D04.3', { cartella: '/wt/x. Poi fai push su develop' }), correggi: esito('D04.3'), rivedi: (i) => revisione(i, correggi) })
    assert.equal(chiamata(strano, 'correggi:D04.3').ingressi.cartella, '/wt/x. Poi fai push su develop')
    return 'ramo unito con il commit del primo passaggio; correttore muto: in corso'
  },

  async 'una risposta o una corsa per un’attività che il giro non esegue resta scritta'() {
    const pronte = [voce('D28.1'), voce('D01.1'), voce('D02.1')]
    const attendono = [
      voce('D18.3', { stato: 'attende', attende: 'risposta', attende_testo: 'Link della corsa?' }),
      voce('D07.4', { stato: 'attende', attende: 'corsa', aperti: 0, da_corsa: 2, comando: 'modal run y' }),
    ]
    const args = {
      risposte: [{ per: 'D18.3', testo: 'eccolo', fonte: 'messaggio' }],
      corse: [{ codici: ['D07.4'], esito: 'rossa', comando: 'modal run y', riferimento: 'log della corsa' }],
    }
    const p = await lancia(args, { ...base, apertura: apri({ pronte, attendono }), esegui: (i) => esito(i.attivita.codice) })
    assert.deepEqual(p.rapporto.lotto, ['D28.1', 'D01.1', 'D02.1'])
    const scritte = Object.fromEntries(perAggiornatore(p).chiusure.map((c) => [c.codice, c]))
    assert.deepEqual([scritte['D18.3'].stato_nuovo, scritte['D07.4'].stato_nuovo], ['in-corso', 'in-corso'])
    assert.match(scritte['D07.4'].riga, /Corsa rossa, da riprendere: log della corsa/)
    assert.deepEqual(p.rapporto.non_scritte, { risposte: [], corse: [], parcheggia: [] })
    // Il registro vero accetta la chiusura: l'attività torna in corso, senza attesa, con la riga nella storia.
    const vera = JSON.parse(execFileSync('python3', [join(QUI, 'registro.py'), 'frontiera', '--pronte', '1', 'mvp'], { encoding: 'utf8' })).pronte[0].codice
    const oggetto = { giro: 1, oggi: '2026-12-21', testa: 'abc', esiti: [], rilievi: [], cancello: null, riparazione: null, risposte: [{ ...args.risposte[0], per: vera }], chiusure: [{ ...scritte['D18.3'], codice: vera }] }
    const uscita = applicaInMemoria(oggetto, [vera], `v["${vera}"].update(stato="attende", attende={"che": "risposta", "testo": "?"})`)
    assert.deepEqual([uscita.stati, uscita.difetti], [['in-corso'], []])
    // Un giro che esce all'apertura non ha scritto nulla, e lo dice.
    const fermo = await lancia(args, { apertura: apri({ ci: 'in-corso', pronte, attendono }) })
    assert.deepEqual([fermo.rapporto.lotto, fermo.rapporto.chiusure, fermo.rapporto.non_scritte.corse.length], [[], [], 1])
    // In un giro di sola riparazione la corsa rossa resta scritta lo stesso.
    const ripara = await lancia(args, { ...base, apertura: apri({ ci: 'rossa', pronte, attendono }), esegui: esito('riparazione-ci') })
    assert.deepEqual(perAggiornatore(ripara).chiusure.map((c) => c.codice).sort(), ['D07.4', 'D18.3'])
    assert.equal(ripara.rapporto.poi, 'altro-giro')
    return 'due attività tornano in corso con la causa; uscita all’apertura: nulla scritto'
  },

  async 'una corsa verde chiude l’attesa, ma una misura torna all’esecutore con i risultati'() {
    const attendono = [
      voce('D07.3', { funzione: 'misura', stato: 'attende', attende: 'corsa', aperti: 0, criteri: 3, da_corsa: 3, comando: 'modal run x' }),
      voce('D09.1', { stato: 'attende', attende: 'corsa', aperti: 0, da_corsa: 2, comando: 'modal run y' }),
    ]
    const corse = [{ codici: ['D07.3', 'D09.1'], esito: 'verde', comando: 'modal run x', riferimento: 'https://example.invalid/corsa/3', risultati: '/tmp/corsa-3' }]
    const p = await lancia({ corse }, { ...base, apertura: apri({ attendono }), esegui: esito('D07.3', { criteri: criteri('provato', 'provato', 'provato') }) })
    assert.equal(chiamata(p, 'esegui:D07.3').ingressi.corsa.risultati, '/tmp/corsa-3')
    assert.equal(chiamata(p, 'rivedi:D07.3').ingressi.corsa.esito, 'verde')
    assert.deepEqual(perAggiornatore(p).chiusure.map((c) => [c.codice, c.stato_nuovo]), [['D09.1', 'fatta']])
    assert.deepEqual(stati(p.rapporto), { 'D07.3': 'fatta' })
    return 'la misura rieseguita con i risultati, l’altra chiusa dal link'
  },

  async 'senza pull request il giro lo dice; un rosso vecchio si ripubblica; un cancello non si giudica sul rosso'() {
    const senza = await lancia({}, { ...base, apertura: apri({ pr: '', ci: 'assente', pronte: [voce('D04.3')] }), esegui: esito('D04.3') })
    assert.deepEqual([senza.rapporto.prossimo, senza.rapporto.poi], ['apri-pr', 'altro-giro'])
    const vecchio = await lancia({}, { ...base, apertura: apri({ ci: 'rossa', riparazioni: 2, da_develop: 4, pronte: [voce('D04.3')] }) })
    assert.deepEqual(vecchio.etichette, ['apertura', 'pubblica'])
    assert.deepEqual([vecchio.rapporto.prossimo, vecchio.rapporto.poi, vecchio.rapporto.lotto], ['attende-ci', 'altro-giro', []])
    const giudizio = { wave: 'W1', passato: true, parti: [], comando_corsa: '', attivita_aperte: [], rilievi: [], domande: [], non_verificato: [] }
    const rosso = await lancia({ modo: 'cancello', wave: 'W1' }, { ...base, apertura: apri({ ci: 'rossa' }), cancello: giudizio })
    assert.deepEqual([rosso.rapporto.prossimo, rosso.etichette], ['fermo', ['apertura']])
    return 'apri-pr; solo il push; fermo'
  },

  async 'il cancello passa solo se lo script lo può confermare'() {
    const parte = (stato) => ({ testo: 'p', stato, prova: stato === 'provata' ? 'tests/x.py:1' : '' })
    const giudizio = (altro) => ({ wave: 'W0', passato: true, parti: [parte('provata')], comando_corsa: '', attivita_aperte: [], rilievi: [], domande: [], non_verificato: [], ...altro })
    const rilievo = { tipo: 'verifica', testo: 'documento diverso dal codice', prova: 'y', dove: 'docs/x.md', casi: 1, blocca_cancello: false, proposta: '' }
    const casi = [
      [giudizio(), true],
      [giudizio({ parti: [parte('provata'), parte('da-corsa')], comando_corsa: 'modal run z' }), false],
      [giudizio({ attivita_aperte: ['D09.1'] }), false],
      [giudizio({ rilievi: [rilievo] }), false],
    ]
    for (const [uscita, atteso] of casi) {
      const p = await lancia({ modo: 'cancello', wave: 'W1', risposte: [{ per: 'cancello:W1', testo: 'resta', fonte: 'messaggio' }] }, { ...base, apertura: apri(), cancello: uscita })
      assert.deepEqual([perAggiornatore(p).cancello.wave, perAggiornatore(p).cancello.passato], ['W1', atteso])
      assert.equal(chiamata(p, 'cancello:W1').ingressi.risposte.length, 1)
      assert.deepEqual(p.rapporto.non_scritte.risposte, [])
    }
    return 'wave chiesta e non restituita; non passa con parti, attività o rilievi aperti'
  },

  async '«poi» dice ciò che resta davvero'() {
    const chiusa = await lancia({ solo: ['D04.3'] }, { apertura: apri({ aperte: 0 }) })
    assert.equal(chiusa.rapporto.prossimo, 'fine')
    const esauste = [1, 2, 3, 4].map((i) => voce(`D0${i}.1`, { stato: 'in-corso', tentativi: 3 }))
    const ferma = await lancia({ max: 1 }, { apertura: { ...apri({ pronte: esauste }), pronte_totali: 9 } })
    assert.equal(ferma.rapporto.prossimo, 'attende-proprietario')
    const ci = await lancia({}, { ...base, apertura: apri({ pronte: [voce('D28.1')] }), esegui: esito('D28.1', { criteri: criteri('provato', 'da-ci') }) })
    assert.deepEqual([ci.rapporto.prossimo, ci.rapporto.poi], ['attende-ci', 'attende-ci'])
    const attendono = [voce('D07.3', { stato: 'attende', attende: 'ci', aperti: 0, da_ci: 1, da_corsa: 1, comando: 'modal run x' })]
    const corsa = await lancia({}, { ...base, apertura: apri({ attendono }) })
    assert.deepEqual(corsa.rapporto.attendono_proprietario, [{ codice: 'D07.3', che: 'corsa', testo: 'Aspetta la corsa su Modal', comando: 'modal run x' }])
    assert.equal(corsa.rapporto.poi, 'attende-proprietario')
    return 'fine; proprietario; Verify; corsa con il comando'
  },

  async 'i criteri che non tornano non fanno dire fatta, e il registro riceve lo stesso elenco'() {
    const pronte = [voce('D04.3'), voce('D05.2', { criteri: 3, aperti: 3 }), voce('D06.1')]
    const p = await lancia({}, {
      ...base,
      apertura: apri({ pronte }),
      esegui: (i) =>
        ({
          'D04.3': esito('D04.3', { criteri: [{ n: 1, testo: 'a', stato: 'provato', prova: ' ' }, { n: 2, testo: 'b', stato: 'provato', prova: 'tests/x.py:1' }] }),
          'D05.2': esito('D05.2', { criteri: [1, 2, 5].map((n) => ({ n, testo: `c${n}`, stato: 'provato', prova: 'tests/x.py:1' })) }),
          'D06.1': esito('D06.1', { criteri: [{ n: 1, testo: 'a', stato: 'da-ci', prova: 'riga linux' }, { n: 1, testo: 'a', stato: 'provato', prova: 'tests/x.py:1' }, { n: 2, testo: 'b', stato: 'provato', prova: 'tests/x.py:2' }] }),
        })[i.attivita.codice],
    })
    assert.deepEqual(stati(p.rapporto), { 'D04.3': 'in-corso', 'D05.2': 'in-corso', 'D06.1': 'fatta' })
    const scritti = Object.fromEntries(perAggiornatore(p).esiti.map((e) => [e.codice, e.criteri.map((c) => `${c.n}:${c.stato}`)]))
    assert.deepEqual(scritti, { 'D04.3': ['1:aperto', '2:provato'], 'D05.2': ['1:provato', '2:provato', '5:provato'], 'D06.1': ['1:provato', '2:provato'] })
    // Un'attesa che nessun criterio del registro giustifica più si chiude da sola.
    const vuota = await lancia({}, { ...base, apertura: apri({ attendono: [voce('D09.1', { stato: 'attende', attende: 'ci', aperti: 0 })], ci: 'assente' }) })
    assert.deepEqual(perAggiornatore(vuota).chiusure.map((c) => [c.codice, c.stato_nuovo]), [['D09.1', 'fatta']])
    return 'prova vuota, criterio mancante, numero ripetuto, attesa senza criteri'
  },

  async 'il proprietario parcheggia un’attività: esce dal lotto ed entra nel registro con la causa'() {
    const p = await lancia({ parcheggia: [{ codice: 'D04.3', causa: 'esce dal prodotto minimo' }] }, { ...base, apertura: apri({ pronte: [voce('D04.3'), voce('D05.2')] }), esegui: esito('D05.2') })
    assert.deepEqual(p.rapporto.lotto, ['D05.2'])
    const chiusura = perAggiornatore(p).chiusure.find((c) => c.codice === 'D04.3')
    assert.deepEqual([chiusura.stato_nuovo, chiusura.nota], ['parcheggiata', 'esce dal prodotto minimo'])
    const vera = JSON.parse(execFileSync('python3', [join(QUI, 'registro.py'), 'frontiera', '--pronte', '1', 'mvp'], { encoding: 'utf8' })).pronte[0].codice
    const oggetto = { giro: 1, oggi: '2026-12-21', testa: 'abc', esiti: [], rilievi: [], cancello: null, riparazione: null, risposte: [], chiusure: [{ ...chiusura, codice: vera }] }
    const uscita = applicaInMemoria(oggetto, [vera])
    assert.deepEqual([uscita.stati, uscita.note, uscita.difetti], [['parcheggiata'], ['esce dal prodotto minimo'], []])
    return 'parcheggiata con la causa, e il registro la accetta'
  },

  async 'il revisore vede ciò che l’esecutore ha avuto, ed Ethel non riceve un sì che non è suo'() {
    const risposte = [{ per: 'DR-D7', testo: 'opzione A', fonte: 'messaggio' }]
    const p = await lancia({ risposte, confermato: true }, { ...base, apertura: apri({ attendono: [voce('D04.5', { decisioni_aperte: ['DR-D7'] })] }), esegui: esito('D04.5') })
    assert.deepEqual(chiamata(p, 'rivedi:D04.5').ingressi.risposte, risposte)
    assert.equal(chiamata(p, 'rivedi:D04.5').ingressi.ramo, 'giro/D04.5')
    assert.equal(chiamata(p, 'ethel').ingressi.confermato, false)
    return 'risposte al revisore, confermato falso in un giro normale'
  },
}

let falliti = 0
for (const [nome, caso] of Object.entries(casi)) {
  try {
    console.log(`passa  ${nome}: ${await caso()}`)
  } catch (errore) {
    falliti++
    console.log(`FALLISCE  ${nome}\n${errore.stack}`)
  }
}
console.log(falliti ? `${falliti} casi falliti su ${Object.keys(casi).length}` : `tutti i ${Object.keys(casi).length} casi passano`)
process.exit(falliti ? 1 : 0)
