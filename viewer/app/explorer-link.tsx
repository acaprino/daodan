// The map of the run, on its own page: the one link to it, in the window's action bar. A browser opens it in a tab; in a window of its
// own there are no tabs, and the map has the way back.
import { useWindow } from '@acaprino/imago';
import { Button, Icon } from '@acaprino/sigrid/primitives';
import { model } from './use-model.ts';

// `small`: the icon alone, in a header.
export function ExplorerLink({ small = false }: { small?: boolean }) {
  const { own } = useWindow();
  const word = small ? null : 'Apri l’esploratore', label = small ? 'Apri l’esploratore' : undefined;
  return <Button variant={small ? 'ghost' : 'outline'} size={small ? 'icon-sm' : undefined} asChild>{own
    ? <a href={model.explorerUrl()} aria-label={label}><Icon name="graph" />{word}</a>
    : <a href={model.explorerUrl()} target="_blank" rel="noopener" aria-label={label}><Icon name="external" />{word}</a>}</Button>;
}
