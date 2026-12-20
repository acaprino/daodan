import { randomBytes } from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';

const STREAM_PATHS = new Set(['/dev/stdout', '/dev/stderr', '/dev/null']);

/**
 * Writes `text` to `file` by way of a temporary file in the same folder, so that a reader never finds half of it.
 * A link at `file` is replaced, never followed: the analysed repository may have put it there to point outside.
 */
export async function writeAtomically(file: string, text: string): Promise<void> {
  // A device such as /dev/stdout or a FIFO cannot be replaced by a rename: write into it.
  // `lstat` refuses a symlink in a working folder even when it points at a FIFO or device outside;
  // only the kernel's `/dev/stdout`, `/dev/stderr`, `/dev/null` and `/dev/fd/<n>` links are followed.
  const link = await fs.lstat(file).catch(() => null);
  let target = link;
  if (link?.isSymbolicLink()) {
    const isKernelStream = STREAM_PATHS.has(file) || /^\/dev\/fd\/\d+$/.test(file);
    target = isKernelStream ? await fs.stat(file).catch(() => null) : null;
  }
  if (target && !target.isFile() && !target.isDirectory()) {
    await fs.writeFile(file, text, 'utf8');
    return;
  }
  const temporary = path.join(
    path.dirname(file),
    `.${path.basename(file)}.${randomBytes(4).toString('hex')}.tmp`
  );
  try {
    await fs.writeFile(temporary, text, { encoding: 'utf8', flag: 'wx' });
    await fs.rename(temporary, file);
  } catch (err) {
    await fs.rm(temporary, { force: true });
    throw err;
  }
}
