// The flow `ref` as it was last read: while it is read again, the part of the graph drawn around its steps stays where it is.
import { useRef } from 'react';
import type { FlowDetail } from './projection.ts';

export function useLastFlow(read: FlowDetail | null, ref: string | null): FlowDetail | null {
  const last = useRef<FlowDetail | null>(null);
  if (read) last.current = read;
  return read ?? (last.current?.flow === ref ? last.current : null);
}
