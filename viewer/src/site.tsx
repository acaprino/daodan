// A place of the code as the run writes it, «path» or «path:line»: text to read and copy, and where the source can be read (the App,
// with a checkout) the way to it.
import { Button, Text } from '@acaprino/sigrid/primitives';

export type OpenSite = (site: string) => void;

export function SiteText({ site, onOpen }: { site: string; onOpen?: OpenSite | undefined }) {
  if (!onOpen) return <Text variant="note" pre>{site}</Text>;
  return <Button variant="link" size="inline" aria-label={`Leggi ${site} nel codice`} onClick={() => onOpen(site)}><Text variant="note" pre>{site}</Text></Button>;
}
