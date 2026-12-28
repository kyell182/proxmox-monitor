import type { ChangeEvent } from 'react'

/** Fills the script from a file, such as one a teacher hands out. It can still be read and changed after. */
export function ScriptFile({ onRead }: { onRead: (script: string) => void }) {
  async function read(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    // So that the same file can be chosen again after a change.
    event.target.value = ''
    // A file made on Windows has line endings a shell trips over.
    if (file) onRead((await file.text()).replace(/\r\n?/g, '\n'))
  }

  return (
    <label>
      Script uit bestand
      <input type="file" accept=".sh,.bash,.txt,text/plain" onChange={(event) => void read(event)} />
    </label>
  )
}
