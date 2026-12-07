// A place of the code as the run writes it, «path» or «path:line»: text to read and copy, and where the source can be read (the App,
// with a checkout) the way to it.
import { Button, Text } from '@acaprino/sigrid/primitives';

// `can` says which places the code screen can show: a file left out of the reading, or not in the run, stays text.
export type OpenSite = { open: (site: string) => void; can: (site: string) => boolean };

export function SiteText({ site, onOpen }: { site: string; onOpen?: OpenSite | undefined }) {
  if (!onOpen?.can(site)) return <Text variant="note" pre>{site}</Text>;
  return <Button variant="link" size="inline" aria-label={`Leggi ${site} nel codice`} onClick={() => onOpen.open(site)}><Text variant="note" pre>{site}</Text></Button>;
}
