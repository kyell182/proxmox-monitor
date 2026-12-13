import { useValue } from '../useValue'
import { readScriptKey } from './scriptKeyApi'

function commandFor(publicKey: string): string {
  return `mkdir -p /root/.ssh && echo '${publicKey}' >> /root/.ssh/authorized_keys`
}

/** How a person opens one existing container for scripts. Only there when scripts are on. */
export function ScriptKeySection() {
  const { value } = useValue(readScriptKey)
  if (!value?.publicKey) return null
  return (
    <section className="card settings__token">
      <h2>Scripts in bestaande containers</h2>
      <p className="muted">Een AI kan alleen een script voorstellen voor een container die jij zelf openzet. Doe per container:</p>
      <p>1. Voer dit uit in die container (er moet een SSH-server draaien):</p>
      <pre>{commandFor(value.publicKey)}</pre>
      <p>2. Geef hem in Proxmox de tag <code>ai-scripts</code>.</p>
      <p className="muted">Weer dichtzetten: haal de tag weg. Elk script lees je eerst zelf en keur je apart goed.</p>
    </section>
  )
}
