// The engine: which one, its endpoint or Vago installation, Mukade model list and key, whether it answers; and the key's removal, confirmed first.
import { useEffect, useRef, useState } from 'react';
import { Badge, Button, Cluster, Column, Icon, Input, Section, Select, Text } from '@acaprino/sigrid/primitives';
import { Dialog, FormField, Note } from '@acaprino/sigrid/components';
import type { NoteTone } from '@acaprino/sigrid/components';
import {
  DEFAULT_CHOICE, effortChoiceOptions, engineDirty, engineLabel, engineOptions, engineProfileOptions, harnessInstallOptions, hasKey,
  isLocalHarness, keyHelp, modelChoiceOptions, needsEndpoint, NEW_PROFILE, NO_ENGINE, protocolOptions,
} from './engine.ts';
import type { Snapshot } from './snapshot.ts';
import { model, useModel } from './use-model.ts';

const TONE: Record<Snapshot['engineTone'], NoteTone> = { '': 'info', good: 'success', bad: 'error' };

export function EngineForm() {
  const s = useModel();
  const key = useRef<HTMLInputElement>(null);
  const loaded = useRef(false);
  const [removal, setRemoval] = useState<'' | 'asked' | 'confirmed' | 'profile'>('');
  useEffect(() => {
    if (!loaded.current && !s.harnesses) {
      loaded.current = true;
      void model.loadHarnesses();
    }
  }, [s.harnesses]);
  const engine = s.server?.engine, draft = s.engineDraft;
  const endpoint = needsEndpoint(draft?.engine), local = isLocalHarness(draft?.engine);
  const dirty = engineDirty(engine, draft);
  const said = s.engineSaid, tone = TONE[s.engineTone];
  const installs = harnessInstallOptions(s.harnesses, draft?.engine, draft?.harness_target);
  const modelChoices = modelChoiceOptions(s.models, draft?.engine);
  const efforts = effortChoiceOptions(s.models, draft?.engine, draft?.model, draft?.effort);
  const activeEngine = Boolean(draft?.engine && draft.engine !== NO_ENGINE);
  const profiles = engine?.profiles ?? [];
  const profileValue = draft?.profile_id === NEW_PROFILE
    ? NEW_PROFILE
    : (draft?.profile_id ?? engine?.active_profile ?? (profiles[0]?.id ?? NEW_PROFILE));
  const currentSavedProfile = profiles.find(item => item.id === profileValue && item.source === 'saved');
  const usingMukadeEndpoint = Boolean(endpoint && draft?.endpoint?.trim());

  const pickInstall = (target: string) => {
    if (target === DEFAULT_CHOICE) {
      model.editEngine({ harness_target: '', harness_exe: '', harness_root: '' });
      return;
    }
    const wanted = draft?.engine ?? '';
    const found = s.harnesses?.installations.find(item => item.selectable && item.harness === wanted && item.target === target);
    model.editEngine({
      harness_target: target,
      harness_exe: found?.executable ?? '',
      harness_root: found?.home ?? '',
    });
  };
  const pickModel = (value: string) => {
    const currentEffort = (draft?.effort ?? '').trim();
    const nextEfforts = effortChoiceOptions(s.models, draft?.engine, value);
    const keepEffort = Boolean(currentEffort && nextEfforts.some(option => option.value === currentEffort));
    model.editEngine({ model: value, ...(keepEffort ? {} : { effort: '' }) });
  };

  return <Section title="Profili IA" level={3} icon={<Icon name="ai" />} gap="lg"
    end={<Badge variant="secondary" tone={dirty ? 'warning' : engine?.engine ? 'success' : undefined}>{dirty ? 'Modifiche non salvate' : (engine?.profile_label || engineLabel(engine?.engine))}</Badge>}>
    <form noValidate onSubmit={event => { event.preventDefault(); model.saveEngine(); }}>
      <Column gap="md">
        <FormField label="Profilo" help="Scegli un profilo esistente (Codex, Claude Code, endpoint OpenAI o Mukade) oppure creane uno nuovo.">
          <Select value={profileValue} options={engineProfileOptions(profiles, true)}
            disabled={s.engineBusy.includes('profile') || s.engineBusy.includes('save')}
            onValueChange={value => { void model.selectEngineProfile(value); }} />
        </FormField>
        {activeEngine && <FormField label="Nome del profilo" help="Facoltativo: es. OpenAI Lavoro, Claude Sonnet, Codex.">
          <Input placeholder="Generato automaticamente dal motore" value={draft?.profile_label ?? ''}
            onChange={event => model.editEngine({ profile_label: event.target.value })} />
        </FormField>}
        <FormField label="Motore">
          <Select value={draft?.engine ?? NO_ENGINE} options={engineOptions(engine?.engines, draft?.engine)}
            onValueChange={value => model.editEngine({
              engine: value === NO_ENGINE ? null : value,
              endpoint: '',
              model: '',
              effort: '',
              protocol: '',
              api_key: '',
              harness_target: '',
              harness_exe: '',
              harness_root: '',
            })} />
        </FormField>
        {local && <FormField label="Installazione (Vago)">
          <Select value={draft?.harness_target?.trim() || DEFAULT_CHOICE}
            options={installs} onValueChange={pickInstall} />
        </FormField>}
        {endpoint && !usingMukadeEndpoint && <>
          <FormField label="Protocollo">
            <Select value={draft?.protocol || 'openai-chat'} options={protocolOptions(engine?.protocols)}
              onValueChange={value => model.editEngine({ protocol: value })} />
          </FormField>
          <FormField label="Indirizzo dell’endpoint">
            <Input type="url" value={draft?.base_url ?? ''} onChange={event => model.editEngine({ base_url: event.target.value })} />
          </FormField>
        </>}
        {usingMukadeEndpoint && <Note tone="info" announce={false} title={`Profilo Mukade: ${draft?.endpoint}`}>
          <Text>Indirizzo e variabile della chiave sono letti da endpoints.json.</Text>
        </Note>}
        {activeEngine && <>
          {modelChoices.length > 0 && <FormField label="Modelli disponibili (Mukade)">
            <Select value={draft?.model?.trim() ?? ''} options={modelChoices} placeholder="Seleziona un modello…"
              onValueChange={pickModel} />
          </FormField>}
          <FormField label="Modello">
            <Input value={draft?.model ?? ''} onChange={event => model.editEngine({ model: event.target.value })} />
          </FormField>
          <FormField label="Effort">
            <Select value={draft?.effort?.trim() || DEFAULT_CHOICE}
              options={efforts}
              onValueChange={value => model.editEngine({ effort: value === DEFAULT_CHOICE ? '' : value })} />
          </FormField>
        </>}
        {endpoint && !usingMukadeEndpoint && <FormField label="Chiave" help={keyHelp(engine)}>
          <Input ref={key} type="password" autoComplete="new-password" value={draft?.api_key ?? ''}
            onChange={event => model.editEngine({ api_key: event.target.value })} />
        </FormField>}
        <Cluster>
          <Button type="submit" loading={s.engineBusy.includes('save')} disabled={s.engineBusy.includes('forget') || s.engineBusy.includes('profile')}><Icon name="check" />Salva</Button>
          <Button variant="outline" disabled={s.engineBusy.includes('save') || s.engineBusy.includes('forget') || s.engineBusy.includes('profile')}
            onClick={() => model.startNewProfile()}>
            <Icon name="plus" />Nuovo profilo
          </Button>
          <Button variant="outline" loading={s.engineBusy.includes('probe')}
            disabled={!activeEngine || s.engineBusy.includes('forget') || s.engineBusy.includes('profile')}
            onClick={() => { model.probeEngine(); }}>
            <Icon name="refresh" />Prova il motore
          </Button>
          {local && <Button variant="outline" loading={s.engineBusy.includes('harnesses')}
            disabled={s.engineBusy.includes('forget')}
            onClick={() => { model.loadHarnesses(true); }}>
            <Icon name="search" />Cerca harness
          </Button>}
          {activeEngine && <Button variant="outline" loading={s.engineBusy.includes('models')}
            disabled={s.engineBusy.includes('forget')}
            onClick={() => { model.loadModels(); }}>
            <Icon name="refresh" />Carica modelli
          </Button>}
          {endpoint && !usingMukadeEndpoint && hasKey(engine) && <Button variant="outline" loading={s.engineBusy.includes('forget')}
            disabled={s.engineBusy.includes('save') || s.engineBusy.includes('probe') || s.engineBusy.includes('models')}
            onClick={() => setRemoval('asked')}>
            <Icon name="delete" />Rimuovi la chiave
          </Button>}
          {currentSavedProfile && <Button variant="outline" loading={s.engineBusy.includes('profile')}
            disabled={s.engineBusy.includes('save') || s.engineBusy.includes('forget')}
            onClick={() => setRemoval('profile')}>
            <Icon name="delete" />Elimina profilo
          </Button>}
        </Cluster>
      </Column>
    </form>
    {engine?.engine && engine.unkept && <Note tone="warning" announce={false} title="Non conservato per il prossimo avvio."><Text data-selectable="">{engine.unkept}</Text></Note>}
    {/* An error is announced by its note; what went well, or is in course, by the status that holds it. Each outcome is a new note, so
        the same words said again are announced again. */}
    {said && tone === 'error' && <Note key={s.engineSaidAt} tone="error" title={said} data-selectable="" />}
    <Column role="status">{said && tone !== 'error' && <Note key={s.engineSaidAt} tone={tone} title={said} data-selectable="" />}</Column>
    {/* Once confirmed, the button that opened it goes with the key: the focus goes to the field the key is written in. */}
    <Dialog open={removal === 'asked'} onOpenChange={open => { if (!open) setRemoval(''); }} restoreFocusTo={removal === 'confirmed' ? key : undefined}
      title="Rimuovere la chiave?"
      description="La chiave dell’endpoint viene tolta dal deposito delle credenziali del sistema e non si può recuperare: per usare di nuovo il motore dovrai inserirla un’altra volta."
      footer={<>
        <Button variant="ghost" autoFocus onClick={() => setRemoval('')}>Annulla</Button>
        <Button variant="destructive" onClick={() => { setRemoval('confirmed'); model.forgetKey(); }}>Rimuovi la chiave</Button>
      </>} />
    <Dialog open={removal === 'profile'} onOpenChange={open => { if (!open) setRemoval(''); }}
      title="Eliminare il profilo IA?"
      description={`Il profilo «${currentSavedProfile?.label ?? ''}» e la sua eventuale chiave salvata nel deposito delle credenziali verranno rimossi.`}
      footer={<>
        <Button variant="ghost" autoFocus onClick={() => setRemoval('')}>Annulla</Button>
        <Button variant="destructive" onClick={() => { setRemoval(''); void model.deleteEngineProfile(currentSavedProfile?.id); }}>Elimina profilo</Button>
      </>} />
  </Section>;
}
