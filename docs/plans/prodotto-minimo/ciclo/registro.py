"""Legge, aggiorna e controlla registro.json, lo stato del piano per il ciclo di lavoro (README.md accanto).

    python registro.py frontiera [--pronte N] [--nomi A,B] [W2 D04.3 mvp …]   # che cosa può partire, in JSON
    python registro.py attivita D04.3     # la voce di un'attività, con i criteri numerati e i suoi rilievi
    python registro.py applica giro.json  # scrive nel registro ciò che un giro ha prodotto
    python registro.py controlla          # la forma del registro; esce con 1 e l'elenco dei difetti
    python registro.py autoprova          # prova «applica» e «frontiera» su dati fissi in memoria

Solo libreria standard. Il registro lo scrive «applica», lanciato dal ruolo aggiornatore, che poi completa a mano
ciò che chiede giudizio (la destinazione dei rilievi, le attività e le decisioni nuove).
"""
import argparse
import datetime
import graphlib
import json
import pathlib
import re
import sys

REGISTRO = pathlib.Path(__file__).with_name("registro.json")
STATI = {"da-fare", "in-corso", "attende", "fatta", "bloccata", "parcheggiata"}
CHIUSI = {"fatta", "parcheggiata"}
ATTESE = {"decisione", "risposta", "corsa", "ci"}
CRITERI = {"aperto", "provato", "da-ci", "da-corsa", "prima-del-ciclo"}
CLASSI = {"entra", "decisione", "lacuna", "verifica"}
WAVE = {"aperto", "passato"}


def ordine(attivita):
    """Il numero di sequenza, con la lettera delle voci nate dopo (19, 19a, 19b)."""
    numero, lettera = re.fullmatch(r"(\d+)([a-z]*)", attivita["n"]).groups()
    return int(numero), lettera


def conosciuti(registro):
    """I nomi che un giro può citare: «mvp», una wave, il suo cancello, un'attività, una decisione."""
    wave = {w["sigla"] for w in registro["wave"]}
    attivita = {a["codice"] for a in registro["attivita"]}
    decisioni = {d["sigla"] for d in registro["decisioni"]}
    return {"mvp"} | wave | {f"cancello:{w}" for w in wave} | attivita | decisioni


def frontiera(registro, filtri=(), limite=0, nomi=()):
    """Le attività con le dipendenze chiuse: quelle libere di partire e quelle che aspettano qualcuno.

    Un filtro è una wave (W2), un codice (D04.3) o «mvp»; senza filtri passano tutte. Con un limite escono solo le
    prime pronte nell'ordine del piano, e «pronte_totali» dice quante sono. Un'attività ancora da fare aspetta il
    cancello delle wave precedenti (piano.md, 1.3), a meno che un filtro nomini la sua wave o il suo codice.
    «sconosciuti» elenca i filtri e i «nomi» (citati in risposte, corse e parcheggi) che il registro non ha.
    """
    attivita = sorted(registro["attivita"], key=ordine)
    stato = {a["codice"]: a["stato"] for a in attivita}
    decise = {d["sigla"] for d in registro["decisioni"] if d["stato"] == "decisa"}
    dentro = {
        a["codice"]
        for a in attivita
        if not filtri or {a["wave"], a["codice"]} & set(filtri) or ("mvp" in filtri and a["mvp"])
    }
    passate = {w["sigla"] for w in registro["wave"] if w["stato"] == "passato"}
    cancelli = {w["sigla"]: [d for d in w["dopo"] if d not in passate] for w in registro["wave"]}
    pronte, attendono, ferme, wave_chiuse = [], [], [], {}
    for a in attivita:
        if a["codice"] not in dentro or a["stato"] in CHIUSI:
            continue
        mancano = [d for d in a["dopo"] if stato[d] != "fatta"]
        if mancano:
            # Ferma per qualcosa che questo perimetro non può chiudere: una dipendenza fuori o parcheggiata.
            fuori = [d for d in mancano if d not in dentro or stato[d] == "parcheggiata"]
            if fuori:
                ferme.append({"codice": a["codice"], "aspetta": fuori})
            continue
        nominata = {a["wave"], a["codice"]} & set(filtri)
        if a["stato"] == "da-fare" and cancelli[a["wave"]] and not nominata:
            wave_chiuse[a["wave"]] = cancelli[a["wave"]]
            continue
        attesa = a["attende"] or {}
        voce = {k: a[k] for k in ("codice", "n", "wave", "area", "funzione", "corsa", "stato", "titolo", "mvp")}
        voce["madre"] = a["madre"] or ""
        voce["attende"] = attesa.get("che", "")
        voce["attende_testo"] = attesa.get("testo", "")
        voce["comando"] = attesa.get("comando", "")
        voce["decisioni_aperte"] = [d for d in a["decisioni"] if d not in decise]
        voce["criteri"] = len(a["criteri"])
        for chiave, valore in (("aperti", "aperto"), ("da_ci", "da-ci"), ("da_corsa", "da-corsa")):
            voce[chiave] = sum(k["stato"] == valore for k in a["criteri"])
        voce["tentativi"] = sum(a["codice"] in giro["eseguite"] for giro in registro["giri"])
        libera = a["stato"] in ("da-fare", "in-corso") and not voce["decisioni_aperte"]
        (pronte if libera else attendono).append(voce)
    riparazioni = 0
    for giro in reversed(registro["giri"]):
        if not giro["riparazione"]:
            break
        riparazioni += 1
    # Una wave con tutte le attività chiuse aspetta il giudizio del cancello, o la corsa che il giudizio ha chiesto.
    complete = [
        w for w in registro["wave"]
        if w["stato"] == "aperto"
        and any(a["wave"] == w["sigla"] for a in attivita)
        and all(a["stato"] in CHIUSI for a in attivita if a["wave"] == w["sigla"])
    ]

    def giudicata(w):
        """Un giudizio vale finché nessuna attività della wave è cambiata dopo: altrimenti si rigiudica."""
        dopo = (r["giro"] for a in attivita if a["wave"] == w["sigla"] for r in a.get("storia", []))
        return "giudizio" in w and all(giro <= w["giudizio"]["giro"] for giro in dopo)

    return {
        "oggi": datetime.date.today().isoformat(),
        "giro": len(registro["giri"]) + 1,
        "riparazioni": riparazioni,
        "aperte": sum(a["codice"] in dentro and a["stato"] not in CHIUSI for a in attivita),
        "pronte_totali": len(pronte),
        "pronte": pronte[:limite] if limite else pronte,
        "attendono": attendono,
        "ferme": ferme,
        "wave_chiuse": [{"wave": w, "aspetta": c} for w, c in wave_chiuse.items()],
        "cancelli_pronti": [w["sigla"] for w in complete if not giudicata(w)],
        "cancelli_attesi": [
            {"wave": w["sigla"], "comando": w["giudizio"]["comando_corsa"]} for w in complete if giudicata(w)
        ],
        "sconosciuti": sorted((set(filtri) | set(nomi)) - conosciuti(registro)),
    }


def _giudizio_valido(giudizio):
    """Un cancello ha almeno una parte e ogni parte dichiarata provata ha la sua prova."""
    if not isinstance(giudizio, dict) or not isinstance(giudizio.get("passato"), bool):
        return False
    parti = giudizio.get("parti")
    if not isinstance(parti, list) or not parti:
        return False
    for parte in parti:
        if not isinstance(parte, dict) or not isinstance(parte.get("testo"), str) or not parte["testo"].strip():
            return False
        if parte.get("stato") == "provata":
            if not isinstance(parte.get("prova"), str) or not parte["prova"].strip():
                return False
        elif giudizio["passato"] or parte.get("stato") not in ("manca", "da-corsa"):
            return False
    return True


def applica(registro, giro):
    """Porta nel registro ciò che un giro ha prodotto (l'oggetto che lo script del giro dà all'aggiornatore).

    Scrive stati, criteri, prove, risposte, rilievi e la voce del giro. Restituisce ciò che resta da fare a mano.
    """
    n, oggi = giro["giro"], giro["oggi"]
    if any(g["n"] == n for g in registro["giri"]):
        raise SystemExit(f"il giro {n} è già scritto nel registro: correggi a mano ciò che manca, senza riapplicarlo")
    voci = {a["codice"]: a for a in registro["attivita"]}
    decisioni = {d["sigla"]: d for d in registro["decisioni"]}
    cancello = giro.get("cancello")
    if cancello is not None and not _giudizio_valido(cancello):
        raise SystemExit("nulla è stato scritto: giudizio del cancello senza parti o prove valide")
    # Prima di scrivere: un nome che il registro non ha, o una risposta senza parole, non lascia il registro a metà.
    ignoti = [x["codice"] for x in giro["esiti"] + giro["chiusure"] if x["codice"] not in voci]
    ignoti += [cancello["wave"]] if cancello and all(w["sigla"] != cancello["wave"] for w in registro["wave"]) else []
    mute = [r.get("per", "?") for r in giro["risposte"] if not all(r.get(k) for k in ("per", "testo", "fonte"))]
    if ignoti or mute:
        raise SystemExit(
            f"nulla è stato scritto: il registro non ha {', '.join(ignoti) or 'nulla da segnalare'}; "
            f"risposte senza per, testo o fonte: {', '.join(mute) or 'nessuna'}"
        )

    def storia(attivita, riga):
        attivita.setdefault("storia", []).append({"giro": n, "data": oggi, "stato": attivita["stato"], "riga": riga})

    for esito in giro["esiti"]:
        a = voci[esito["codice"]]
        if not esito.get("invariato"):
            a["stato"] = esito["stato_nuovo"]
            a["attende"] = esito.get("attende") if a["stato"] == "attende" else None
            if esito.get("nota"):
                a["nota"] = esito["nota"]
        for criterio in esito["criteri"]:
            # «n» è la posizione nel registro, da 1; 0 è un criterio che il registro non aveva ancora.
            if 1 <= criterio["n"] <= len(a["criteri"]):
                vecchio = a["criteri"][criterio["n"] - 1]
                if vecchio["stato"] != "prima-del-ciclo":
                    vecchio.update(stato=criterio["stato"], prova=criterio["prova"] or None)
            else:
                a["criteri"].append({k: criterio[k] or None for k in ("testo", "stato", "prova")})
        a["prove"] += [p for p in esito["prove"] if p not in a["prove"]]
        storia(a, esito.get("nota") or esito["sintesi"])
    # Una chiusura cambia stato senza un esecutore: un'attesa finita, una risposta arrivata, un parcheggio.
    for chiusura in giro["chiusure"]:
        a = voci[chiusura["codice"]]
        a["stato"] = chiusura["stato_nuovo"]
        a["attende"] = chiusura.get("attende") if a["stato"] == "attende" else None
        if chiusura.get("nota"):
            a["nota"] = chiusura["nota"]
        for prova in chiusura["prove"]:
            for criterio in a["criteri"]:
                if criterio["stato"] == prova["criteri"]:
                    criterio.update(stato="provato", prova=prova["prova"])
        storia(a, chiusura.get("riga") or "Attesa finita: " + "; ".join(p["prova"] for p in chiusura["prove"]))
    resta = []
    al_cancello = []
    for risposta in giro["risposte"]:
        testo = f"{risposta['testo']} ({risposta['fonte']})"
        if risposta["per"] in decisioni:
            decisioni[risposta["per"]].update(stato="decisa", risposta=testo)
        elif risposta["per"] in voci:
            storia(voci[risposta["per"]], "Risposta del proprietario: " + testo)
        elif cancello and risposta["per"] == f"cancello:{cancello['wave']}":
            al_cancello.append(testo)
        else:
            resta.append(f"risposta per {risposta['per']}: non è scritta, in questo giro non ha un destinatario")
    numero = max((int(r["id"][2:]) for r in registro["rilievi"]), default=0)
    for rilievo in giro["rilievi"]:
        numero += 1
        registro["rilievi"].append({"id": f"R-{numero:04d}", "giro": n, **rilievo, "destinazione": ""})
    if cancello:
        wave = next(w for w in registro["wave"] if w["sigla"] == cancello["wave"])
        wave["stato"] = "passato" if cancello["passato"] else "aperto"
        giudizio = {k: cancello[k] for k in ("passato", "parti", "comando_corsa", "domande")}
        wave["giudizio"] = {"giro": n, "data": oggi, **giudizio, "risposte": al_cancello}
    riparazione = giro.get("riparazione")
    registro["giri"].append({
        "n": n,
        "data": oggi,
        "testa": giro["testa"],
        "eseguite": [e["codice"] for e in giro["esiti"]],
        "chiuse": [c["codice"] for c in giro["chiusure"]],
        "riparazione": bool(riparazione),
        "nota": riparazione["sintesi"] if riparazione else "",
    })
    return resta + [
        f"{r['id']}: manca la destinazione ({r['classe']})" for r in registro["rilievi"] if not r["destinazione"]
    ]


def difetti(registro):
    trovati = []
    attivita = registro["attivita"]
    codici = [a["codice"] for a in attivita]
    sigle = {d["sigla"] for d in registro["decisioni"]}
    wave = {w["sigla"] for w in registro["wave"]}
    trovati += [f"codice ripetuto: {c}" for c in sorted({c for c in codici if codici.count(c) > 1})]
    numeri = [a["n"] for a in attivita]
    trovati += [f"numero ripetuto: {n}" for n in sorted({n for n in numeri if numeri.count(n) > 1})]
    for a in attivita:
        c = a["codice"]
        if a["stato"] not in STATI:
            trovati.append(f"{c}: stato sconosciuto {a['stato']!r}")
        if a["wave"] not in wave:
            trovati.append(f"{c}: wave sconosciuta {a['wave']!r}")
        if not re.fullmatch(r"\d+[a-z]*", a["n"]):
            trovati.append(f"{c}: numero non valido {a['n']!r}")
        trovati += [f"{c}: dipende da {d}, che non esiste" for d in a["dopo"] if d not in codici]
        trovati += [f"{c}: aspetta {d}, che non esiste" for d in a["decisioni"] if d not in sigle]
        attesa = a["attende"]
        if (a["stato"] == "attende") != bool(attesa):
            trovati.append(f"{c}: «attende» va compilato solo, e sempre, con lo stato attende")
        if attesa and attesa.get("che") not in ATTESE:
            trovati.append(f"{c}: attesa sconosciuta {attesa.get('che')!r}")
        if a["stato"] in ("bloccata", "parcheggiata") and not a["nota"]:
            trovati.append(f"{c}: {a['stato']} senza la causa in «nota»")
        for criterio in a["criteri"]:
            if criterio["stato"] not in CRITERI:
                trovati.append(f"{c}: criterio con stato sconosciuto {criterio['stato']!r}")
            if criterio["stato"] == "provato" and not criterio["prova"]:
                trovati.append(f"{c}: criterio provato senza prova: {criterio['testo'][:60]}")
        if a["stato"] == "fatta":
            if not a["criteri"] and not a["nota"]:
                trovati.append(f"{c}: fatta senza criteri e senza nota")
            trovati += [f"{c}: fatta con un criterio {k['stato']}: {k['testo'][:60]}"
                        for k in a["criteri"] if k["stato"] not in ("provato", "prima-del-ciclo")]
    try:
        graphlib.TopologicalSorter({a["codice"]: set(a["dopo"]) & set(codici) for a in attivita}).prepare()
    except graphlib.CycleError as errore:
        trovati.append(f"ciclo di dipendenze: {' → '.join(errore.args[1])}")
    for d in registro["decisioni"]:
        if (d["stato"] == "decisa") != bool(d["risposta"]) or d["stato"] not in ("aperta", "decisa"):
            trovati.append(f"{d['sigla']}: stato e risposta non concordano")
    for w in registro["wave"]:
        aperte = [a["codice"] for a in attivita if a["wave"] == w["sigla"] and a["stato"] not in CHIUSI]
        if w["stato"] not in WAVE or (w["stato"] == "passato" and aperte):
            trovati.append(f"{w['sigla']}: stato {w['stato']!r} con {len(aperte)} attività aperte")
        giudizio, passato = w.get("giudizio"), w["stato"] == "passato"
        if (passato or giudizio is not None) and (not _giudizio_valido(giudizio) or giudizio["passato"] != passato):
            trovati.append(f"{w['sigla']}: giudizio del cancello mancante, non valido o diverso dallo stato")
        trovati += [f"{w['sigla']}: aspetta il cancello di {d}, che non esiste" for d in w["dopo"] if d not in wave]
    ids = [r["id"] for r in registro["rilievi"]]
    trovati += [f"rilievo ripetuto: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for r in registro["rilievi"]:
        if r.get("classe") not in CLASSI or not r.get("destinazione") or not r.get("da"):
            trovati.append(f"{r['id']}: servono classe ({', '.join(sorted(CLASSI))}), destinazione e origine")
    giri = [g["n"] for g in registro["giri"]]
    if giri != list(range(1, len(giri) + 1)):
        trovati.append(f"giri non in fila da 1: {giri}")
    return trovati


def registro_di_prova():
    """Un registro nuovo per ogni caso di autoprova e prova.mjs, anche a piano concluso."""
    def voce(codice, n, wave, area, attesa=None):
        return {
            "codice": codice, "n": str(n), "wave": wave, "area": area, "titolo": codice, "mvp": True,
            "funzione": "correzione", "corsa": "no", "madre": None, "dopo": [], "decisioni": [], "nota": None,
            "stato": "attende" if attesa else "da-fare", "attende": {"che": attesa} if attesa else None, "prove": [],
            "criteri": [{"testo": nome, "stato": "da-corsa" if attesa == "corsa" else "aperto", "prova": None}
                        for nome in ("A", "B")],
        }

    return {
        "wave": [{"sigla": w, "dopo": ["W1"] if w == "W2" else [], "stato": "aperto"} for w in ("W0", "W1", "W2")],
        "attivita": [
            voce("D18.1", 1, "W0", "release"), voce("D02.1", 2, "W1", "release"),
            voce("D28.1", 3, "W1", "misura"), voce("D01.1", 4, "W1", "inventario"),
            voce("D18.3", 5, "W0", "release", "risposta"), voce("D07.4", 6, "W1", "avvio", "corsa"),
            voce("D04.3", 7, "W2", "moduli"),
        ],
        "decisioni": [{"sigla": "DR-D7", "stato": "aperta", "risposta": None}], "rilievi": [], "giri": [],
    }


def autoprova():
    """Giri finti in memoria: stati, criteri, attese, risposte, rilievi, cancelli e frontiera."""
    registro = registro_di_prova()
    prima = frontiera(registro, ["mvp"], nomi=["D01.1", "cancello:W1", "D99.9"])
    assert prima["sconosciuti"] == ["D99.9"] and frontiera(registro, ["w2"])["sconosciuti"] == ["w2"]
    assert {"wave": "W2", "aspetta": ["W1"]} in prima["wave_chiuse"]
    assert not any(v["wave"] == "W2" for v in prima["pronte"])
    assert any(v["wave"] == "W2" for v in frontiera(registro, ["W1", "W2"])["pronte"])
    libera = prima["pronte"][0]
    criteri = [{"n": 1, "testo": "", "stato": "da-ci", "prova": "riga linux di .github/verify.json"},
               {"n": 2, "testo": "", "stato": "provato", "prova": "tests/x.py:1"},
               {"n": 0, "testo": "criterio nato nel giro", "stato": "provato", "prova": "tests/x.py:9"}]
    rilievo = {"da": libera["codice"], "tipo": "lacuna", "testo": "x", "prova": "y", "dove": "z", "casi": 1,
               "blocca_cancello": False, "proposta": "", "classe": "lacuna"}
    giro = {
        "giro": prima["giro"], "oggi": "2026-12-21", "testa": "abc1234", "chiusure": [], "cancello": None,
        "riparazione": None,
        "esiti": [{"codice": libera["codice"], "stato_nuovo": "attende", "sintesi": "consegnata", "prove": ["abc1234"],
                   "attende": {"che": "ci", "testo": "Aspetta Verify", "comando": ""}, "criteri": criteri}],
        "risposte": [{"per": "DR-D7", "testo": "sì", "fonte": "messaggio del proprietario"}],
        "rilievi": [rilievo, rilievo, rilievo],
    }
    vuoto = {**giro, "esiti": [], "risposte": [], "rilievi": []}
    assert len(applica(registro, giro)) == 3
    # Un rilievo tolto perché ripete una causa già scritta non fa nascere due volte lo stesso identificativo.
    ultimo = int(registro["rilievi"][-1]["id"][2:])
    del registro["rilievi"][-2]
    for r in registro["rilievi"]:
        r["destinazione"] = r["destinazione"] or "parcheggio"
    assert difetti(registro) == [], difetti(registro)
    dopo = frontiera(registro, ["mvp"])
    voce = next(v for v in dopo["attendono"] if v["codice"] == libera["codice"])
    assert (voce["attende"], voce["da_ci"], voce["aperti"], voce["tentativi"]) == ("ci", 1, 0, 1), voce
    assert dopo["giro"] == prima["giro"] + 1 and dopo["riparazioni"] == 0
    chiusura = {"codice": libera["codice"], "stato_nuovo": "fatta", "attende": None,
                "prove": [{"criteri": "da-ci", "prova": "Verify verde sul commit abc1234"}]}
    assert applica(registro, {**vuoto, "giro": dopo["giro"], "rilievi": [rilievo], "chiusure": [chiusura],
                              "riparazione": {"sintesi": "riparata", "unita": True}}) == [
        "R-%04d: manca la destinazione (lacuna)" % (ultimo + 1)]
    registro["rilievi"][-1]["destinazione"] = "parcheggio"
    assert difetti(registro) == [], difetti(registro)
    fine = frontiera(registro, ["mvp"])
    assert fine["riparazioni"] == 1 and fine["aperte"] == prima["aperte"] - 1
    assert all(v["codice"] != libera["codice"] for v in fine["pronte"] + fine["attendono"])
    assert registro["decisioni"][0]["stato"] == "decisa"
    # Il cancello: un giudizio non passato vale finché nulla cambia nella wave, poi la wave torna da giudicare.
    w1 = [a for a in registro["attivita"] if a["wave"] == "W1"]
    for a in w1[1:]:
        a.update(stato="parcheggiata", attende=None, nota="autoprova")
    w1[0].update(stato="da-fare", attende=None)
    parcheggio = {"codice": w1[0]["codice"], "stato_nuovo": "parcheggiata", "attende": None, "prove": [],
                  "nota": "esce dal prodotto minimo", "riga": "Parcheggiata dal proprietario: esce dal prodotto minimo"}
    applica(registro, {**vuoto, "giro": fine["giro"], "chiusure": [parcheggio]})
    assert (w1[0]["stato"], w1[0]["nota"]) == ("parcheggiata", "esce dal prodotto minimo")
    assert "W1" in frontiera(registro)["cancelli_pronti"]
    giudizio = {"wave": "W1", "passato": False, "parti": [{"testo": "p", "stato": "manca", "prova": ""}],
                "comando_corsa": "", "domande": ["resta dentro?"]}
    risposta = {"per": "cancello:W1", "testo": "resta", "fonte": "messaggio"}
    assert applica(registro, {**vuoto, "giro": fine["giro"] + 1, "cancello": giudizio, "risposte": [risposta]}) == []
    atteso = frontiera(registro)
    assert {"wave": "W1", "comando": ""} in atteso["cancelli_attesi"] and "W1" not in atteso["cancelli_pronti"]
    assert next(w for w in registro["wave"] if w["sigla"] == "W1")["giudizio"]["risposte"] == ["resta (messaggio)"]
    riapre = {"codice": w1[0]["codice"], "stato_nuovo": "parcheggiata", "attende": None, "prove": [], "riga": "di nuovo"}
    assert applica(registro, {**vuoto, "giro": fine["giro"] + 2, "chiusure": [riapre], "risposte": [risposta]}) != []
    assert "W1" in frontiera(registro)["cancelli_pronti"]
    assert difetti(registro) == [], difetti(registro)
    passato = {**giudizio, "passato": True, "domande": [],
               "parti": [{"testo": "p", "stato": "provata", "prova": "tests/x.py:1"}]}
    applica(registro, {**vuoto, "giro": fine["giro"] + 3, "cancello": passato})
    assert difetti(registro) == [], difetti(registro)
    assert any(v["wave"] == "W2" for v in frontiera(registro, ["mvp"])["pronte"])
    wave = next(w for w in registro["wave"] if w["sigla"] == "W1")
    valido = wave["giudizio"]
    parte = valido["parti"][0]
    for parti in ([], [{**parte, "stato": "manca"}], [{**parte, "testo": ""}], [{**parte, "prova": " "}]):
        wave["giudizio"] = {**valido, "parti": parti}
        assert difetti(registro)
    wave["giudizio"] = valido
    # Ciò che «applica» rifiuta prima di scrivere.
    rifiutati = [
        {**giro, "giro": 1},
        {**vuoto, "giro": 99, "chiusure": [{**chiusura, "codice": "D99.9"}]},
        {**vuoto, "giro": 99, "risposte": [{"per": "DR-D7", "testo": "", "fonte": ""}]},
        {**vuoto, "giro": 99, "cancello": {**passato, "parti": []}},
        {**vuoto, "giro": 99, "cancello": {**passato, "parti": [{**parte, "prova": " "}]}},
    ]
    scritti = len(registro["giri"])
    for rifiutato in rifiutati:
        try:
            applica(registro, rifiutato)
        except SystemExit:
            continue
        raise AssertionError(f"un giro da rifiutare è stato scritto: {rifiutato['giro']}")
    assert len(registro["giri"]) == scritti
    return "autoprova passata: il registro su disco non è stato toccato"


def main(argv):
    lettore = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    comandi = lettore.add_subparsers(dest="comando", required=True)
    comando = comandi.add_parser("frontiera")
    comando.add_argument("--pronte", type=int, default=0)
    comando.add_argument("--nomi", default="")
    comando.add_argument("filtri", nargs="*")
    comandi.add_parser("attivita").add_argument("codice")
    comandi.add_parser("applica").add_argument("file")
    comandi.add_parser("controlla")
    comandi.add_parser("autoprova")
    scelta = lettore.parse_args(argv[1:])
    if scelta.comando == "autoprova":
        print(autoprova())
        return 0
    registro = json.loads(REGISTRO.read_text(encoding="utf-8"))
    if scelta.comando == "frontiera":
        nomi = [nome for nome in scelta.nomi.split(",") if nome]
        print(json.dumps(frontiera(registro, scelta.filtri, scelta.pronte, nomi), ensure_ascii=False, indent=1))
        return 0
    if scelta.comando == "attivita":
        voce = next((a for a in registro["attivita"] if a["codice"] == scelta.codice), None)
        if voce is None:
            print(f"nessuna attività con il codice {scelta.codice}")
            return 1
        voce = {**voce, "criteri": [{"n": i, **k} for i, k in enumerate(voce["criteri"], 1)]}
        decisioni = [d for d in registro["decisioni"] if d["sigla"] in voce["decisioni"]]
        # I rilievi già nati da questa attività: chi la riprende non li riferisce una seconda volta.
        rilievi = [r for r in registro["rilievi"] if r.get("da") == scelta.codice]
        print(json.dumps({**voce, "decisioni": decisioni, "rilievi": rilievi}, ensure_ascii=False, indent=1))
        return 0
    if scelta.comando == "applica":
        restano = applica(registro, json.loads(pathlib.Path(scelta.file).read_text(encoding="utf-8")))
        REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("\n".join(restano) or "giro scritto nel registro: nulla da completare a mano")
        return 0
    trovati = difetti(registro)
    print("\n".join(trovati) or f"registro in ordine: {len(registro['attivita'])} attività")
    return 1 if trovati else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
