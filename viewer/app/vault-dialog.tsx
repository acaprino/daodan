// The window of the vault (`vault.ts`): it opens the vault with its password, makes it where there is none yet, says where its file is
// and, where the password is lost, sets it aside for an empty one. It opens by itself with the page and before what needs the vault
// (`model.ts`), and from the palette. What is typed stays in its form, which goes when the window closes.
import { Button, Cluster, Column, Icon, Text } from '@acaprino/sigrid/primitives';
import { CopyButton, DescriptionList, Dialog, Note } from '@acaprino/sigrid/components';
import { useCommand } from '@acaprino/sigrid/assemblies';
import { Fold } from '../src/listed.tsx';
import { PasswordForm } from './password-form.tsx';
import { LEAST_PASSWORD } from './password.ts';
import { ELSEWHERE, VAULT } from './vault.ts';
import { model, useModelSlice } from './use-model.ts';

const FORM = 'daodan-vault-form';

// Where the file is, and what to do with it for another computer.
const Place = ({ path, text }: { path: string; text?: string }) => <Column gap="sm">
  {text && <Text as="p" variant="soft">{text}</Text>}
  <DescriptionList aria-label="Dov’è la cassaforte" items={[{ name: 'File', value: path, code: true }]} />
  <Cluster><CopyButton value={path} label="Copia il percorso" showLabel variant="outline" size="sm" /></Cluster>
</Column>;

export function VaultDialog() {
  const vault = useModelSlice(s => s.server?.vault), view = useModelSlice(s => s.vaultView);
  const busy = useModelSlice(s => s.vaultBusy), error = useModelSlice(s => s.vaultError);
  useCommand({ id: 'daodan.vault', label: 'Cassaforte…', group: 'File', icon: <Icon name="lock" />, when: vault !== undefined && view === null, run: () => model.showVault() });
  if (!vault) return null;
  const words = view && VAULT[view], form = view === 'locked' || view === 'none' ? view : null;
  return <Dialog open={view !== null} onOpenChange={open => { if (!open) model.hideVault(); }} title={words?.title ?? ''} description={words?.description}
    footer={view === 'restart' ? <>
      <Button key="keep" variant="ghost" autoFocus disabled={busy} onClick={() => model.showVault()}>Annulla</Button>
      <Button key="restart" variant="destructive" loading={busy} onClick={() => { void model.restartVault(); }}>{words?.action}</Button>
    </> : <>
      <Button key="close" variant="ghost" disabled={busy} onClick={model.hideVault}>{form ? 'Più tardi' : 'Chiudi'}</Button>
      {form && <Button key="send" type="submit" form={FORM} loading={busy}>{words?.action}</Button>}
    </>}>
    <Column gap="lg" data-selectable="">
      {form && vault.plain && <Note tone="warning" announce={false} title="Una parte è ancora in chiaro su questo PC.">
        <Text>Appena la cassaforte è aperta Daodan la sposta lì dentro e cancella i file in chiaro.</Text></Note>}
      {form && <PasswordForm key={form} id={FORM} ask={form === 'none' ? 'new' : 'current'} help={`Almeno ${LEAST_PASSWORD} caratteri.`} refused={error}
        onSend={password => { void model.openVault(password); }} />}
      {form === 'locked' && <Cluster><Button variant="link" size="inline" disabled={busy} onClick={() => model.showVault('restart')}>Password dimenticata</Button></Cluster>}
      {form === 'none' && <Fold label="Hai già una cassaforte su un altro PC?"><Place path={vault.path} text={ELSEWHERE.none} /></Fold>}
      {view === 'open' && <Place path={vault.path} text={ELSEWHERE.open} />}
      {view === 'unreadable' && <>
        {vault.cause && <Text as="p" variant="note">{vault.cause}</Text>}
        <Place path={vault.path} />
        <Cluster><Button variant="outline" size="sm" onClick={() => model.showVault('restart')}>{VAULT.restart.action}</Button></Cluster>
      </>}
      {!form && error && <Note tone="error" title={error} />}
    </Column>
  </Dialog>;
}
