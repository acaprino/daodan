// A value the person gives in a field that hides it (`hidden-value.tsx`): it is one line. It draws nothing.
export const MANY_LINES = 'Un valore di più righe non entra in questo campo: se i manifest indicano un file, sceglilo fra i file dell’avvio.';
// Whether what is pasted goes on after a line break: a field of one line would take it with a space for each break, and the start would
// get another value without a word. A break at the end comes with a copied line, and the browser drops it. Pasted text has no grammar to read.
export const manyLines = (pasted: string) => /[\r\n][^\r\n]/.test(pasted);
