// The window of the commands: those the person or the assistant stated for the folders of the project, each with who stated it,
// «Conferma» for a proposal and its removal; and the form that sets the person's own for a kind and a folder, which enters the list of
// the commands to run (`command-list.tsx`) and runs when it is started from there, in the container. It opens from an action of the
// plan that runs a command and from a slot of the list (`model.showCommand`), and from the palette, which is where a folder with no
// action of its own (a start the pre-map did not find, the tests of a folder) is set.
import { Badge, Button, Cluster, Column, Icon, Input, Section, Select, Text, Textarea } from '@acaprino/sigrid/primitives';
import { DescriptionList, Dialog, FormField } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { commandFacts, draftErrors, gradeOf, isReady, KINDS, titleOf, workOf } from './commands.ts';
import type { DraftErrors } from './commands.ts';
import type { Command, CommandKind } from './server.ts';
import { ctx, isOpenedFile } from './snapshot.ts';
import { model, useModel } from './use-model.ts';

// The form is in the window's body and its button in the footer: the button names the form.
const FORM = 'daodan-command-form';

// A command kept: what it does and where, its words, who stated it; «Conferma» while it is proposed, the assistant's or another
// author's.
export function KeptCommand({ command }: { command: Command }) {
  const s = useModel(), busy = s.commandBusy, opened = isOpenedFile(s);
  const grade = gradeOf(command), title = titleOf(command);
  return <Section title={title} level={3} icon={<Icon name="terminal" />} end={<Badge variant="secondary" tone={grade.tone}>{grade.badge}</Badge>}>
    <DescriptionList aria-label={title} items={commandFacts(command, opened)} />
    {(!opened || command.grade === 'proposto') && <Cluster>
      {command.grade === 'proposto' && <Button size="sm" variant="outline" aria-label={`Conferma il comando: ${title}`}
        loading={busy === workOf('confirm', command)} disabled={busy !== ''} onClick={() => { model.confirmCommand(command); }}>
        <Icon name="check" />Conferma</Button>}
      {!opened && <Button size="sm" variant="ghost" aria-label={`Togli il comando: ${title}`}
        loading={busy === workOf('remove', command)} disabled={busy !== ''} onClick={() => { model.removeCommand(command); }}>
        <Icon name="delete" />Togli il comando</Button>}
    </Cluster>}
  </Section>;
}

export function CommandDialog() {
  const s = useModel();
  const draft = s.commandDraft, busy = s.commandBusy, kept = s.server?.commands ?? [], opened = isOpenedFile(s);
  useCommand({ id: 'daodan.commands', label: 'Comandi del progetto…', group: 'Analisi', icon: <Icon name="terminal" />,
    when: ctx(s) !== null && draft === null, run: () => model.showCommand('tests', '.') });
  const errors: DraftErrors = draft ? draftErrors(draft) : {};
  return <Dialog open={draft !== null} onOpenChange={open => { if (!open) model.hideCommand(); }} drawer
    title="Comandi del progetto"
    description={opened
      ? 'Gli autori indicati nel file non sono verificati. La conferma vale solo per la copia aperta. Per eseguire i comandi servono i sorgenti del progetto.'
      : 'Il comando che imposti entra nell’elenco dei comandi da eseguire, già scelto davanti a quelli della CI e del progetto, e gira quando lo avvii, solo nel container. Quello proposto dall’assistente, o impostato da un altro autore, aspetta la tua conferma.'}
    footer={<>
      <Button variant="ghost" disabled={busy !== ''} onClick={model.hideCommand}>Chiudi</Button>
      {!opened && <Button type="submit" form={FORM} loading={busy === 'set'} disabled={busy !== '' || !draft || !isReady(draft)}>
        <Icon name="check" />Imposta il comando</Button>}
    </>}>
    {draft && <Column gap="lg" data-selectable="">
      {kept.length === 0 && <Text as="p" variant="muted">Nessun comando impostato o proposto per questo progetto.</Text>}
      {kept.map(command => <KeptCommand key={JSON.stringify([command.kind, command.root, command.runner])} command={command} />)}
      {!opened && <Section title="Il tuo comando" level={3} icon={<Icon name="rename" />}>
        <form id={FORM} noValidate onSubmit={event => { event.preventDefault(); model.setCommand(); }}>
          <Column gap="md">
            <FormField label="Che cosa fa">
              <Select value={draft.kind} options={[...KINDS]} onValueChange={value => model.editCommand({ kind: value as CommandKind })} />
            </FormField>
            <FormField label="Cartella" help="Dalla radice del progetto: «.» è la radice." error={errors.root}>
              <Input mono value={draft.root} onChange={event => model.editCommand({ root: event.target.value })} />
            </FormField>
            <FormField label="Comando" help="Una parola per riga, come il programma le riceve: npm, run, dev.">
              <Textarea mono rows={3} maxRows={8} value={draft.words} onChange={event => model.editCommand({ words: event.target.value })} />
            </FormField>
            {draft.kind === 'starts' && <FormField label="Porta" help="Facoltativa: quella su cui l’app risponde." error={errors.port}>
              <Input short="xs" inputMode="numeric" value={draft.port} onChange={event => model.editCommand({ port: event.target.value })} />
            </FormField>}
          </Column>
        </form>
      </Section>}
    </Column>}
  </Dialog>;
}
