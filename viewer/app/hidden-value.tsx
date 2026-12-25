// The field of a value the person gives and the page hides: of a variable of a start, or asked in the conversation of an exploration.
// It takes one line (`hidden.ts`): what is pasted on several is left out, and the field says where such a value goes.
import { useState } from 'react';
import type { ReactNode, Ref } from 'react';
import { Input } from '@acaprino/sigrid/primitives';
import { FormField } from '@acaprino/sigrid/components';
import { MANY_LINES, manyLines } from './hidden.ts';

// `new-password`: a browser ignores `off` on a hidden field, and would fill in the password it saved for the vault.
export function HiddenValue({ label, help, onValue, ...field }: {
  label: ReactNode; help?: ReactNode; value: string; onValue: (value: string) => void;
  ref?: Ref<HTMLInputElement>; disabled?: boolean; placeholder?: string; 'aria-label'?: string; onBlur?: () => void;
}) {
  const [refused, setRefused] = useState(false);
  return <FormField label={label} help={help} error={refused ? MANY_LINES : undefined}>
    <Input {...field} type="password" autoComplete="new-password"
      onChange={event => { setRefused(false); onValue(event.target.value); }}
      onPaste={event => {
        const many = manyLines(event.clipboardData.getData('text'));
        if (many) event.preventDefault();
        setRefused(many);
      }} />
  </FormField>;
}
