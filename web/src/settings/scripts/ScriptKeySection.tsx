// Opening a container for scripts.

import { useState } from 'react'
import { useValue } from '../useValue'
import { fromServer } from './commands'
import { CopyButton } from './CopyButton'
import { readScriptKey, type ScriptKey } from './scriptKeyApi'

function OpenContainer({ publicKey, containers }: ScriptKey) {
  const [chosen, setChosen] = useState<number | null>(null)
  const container = containers.find((candidate) => candidate.vmid === chosen) ?? containers[0]
  if (!container) return <p className="muted">Er zijn nog geen containers om open te zetten.</p>
  const command = fromServer(container.vmid, publicKey)
  return (
    <>
      <label className="form">
        Container
        <select value={container.vmid} onChange={(event) => setChosen(Number(event.target.value))}>
          {containers.map(({ vmid, name, isOpen }) => (
            <option key={vmid} value={vmid}>{name} ({vmid}){isOpen ? ', heeft de tag al' : ''}</option>
          ))}
        </select>
      </label>
      <p>1. Kies in Proxmox de server <code>{container.node}</code>, open <code>Shell</code> en plak dit als één regel. De container moet aanstaan en een SSH-server hebben.</p>
      <pre key={command}>{command}</pre>
      <CopyButton key={container.vmid} text={command} />
      <p>2. Geef <code>{container.name}</code> in Proxmox de tag <code>ai-scripts</code>.</p>
    </>
  )
}

/** How a person opens one existing container for scripts. Only there when scripts are on. */
export function ScriptKeySection() {
  const { value } = useValue(readScriptKey)
  if (!value?.publicKey) return null
  return (
    <section className="card settings__token">
      <h2>Scripts in bestaande containers</h2>
      <p className="muted">Een AI kan alleen een script voorstellen voor een container die jij zelf openzet. Dat doe je één keer per container.</p>
      <OpenContainer publicKey={value.publicKey} containers={value.containers} />
      <p className="muted">Weer dichtzetten: haal de tag weg. Elk script lees je eerst zelf en keur je apart goed.</p>
    </section>
  )
}
