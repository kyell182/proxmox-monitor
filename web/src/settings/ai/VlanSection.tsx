// Which VLANs an AI may choose.

import { useState, type FormEvent } from 'react'
import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { useValue } from '../useValue'
import { parseVlans, readVlans, saveVlans, type AllowedVlans } from './vlans'

const HELP = 'Nummers met een komma ertussen, bijvoorbeeld 0, 10. Met 0 mag een machine ook uit haar VLAN. Leeg = de AI kan geen VLAN wijzigen.'

function VlanForm({ allowed, onSaved }: { allowed: AllowedVlans; onSaved: () => void }) {
  const [text, setText] = useState(allowed.vlans.join(', '))
  const { message, clear, refuse, attempt } = useAttempt()
  const save = (event: FormEvent) => {
    event.preventDefault()
    const vlans = parseVlans(text)
    if (!vlans) return refuse('Gebruik alleen nummers van 0 tot 4094.')
    void attempt(async () => { await saveVlans(vlans); onSaved() }, 'Opgeslagen.')
  }
  return (
    <form className="form" onSubmit={save}>
      <label>Toegelaten VLAN's<input value={text} inputMode="numeric" placeholder="geen" onChange={(event) => { setText(event.target.value); clear() }} /></label>
      <p className="muted">{HELP}</p>
      <AttemptMessage message={message} />
      <div className="actions"><button type="submit" className="primary small">VLAN's opslaan</button></div>
    </form>
  )
}

/** Only shown when this monitor carries out proposals itself. */
export function VlanSection() {
  const { value: allowed, error, reload } = useValue(readVlans)
  if (!allowed && !error) return null
  return (
    <section className="card">
      <h2>VLAN's die de AI mag kiezen</h2>
      <p className="muted">De AI kan alleen voorstellen om een machine in een van deze VLAN's te zetten; een beheerder keurt elk voorstel goed. Een machine met de tag <code>ai-no-vlan</code> blijft zoals ze is. Locaties met een agent hebben hun eigen lijst in <code>agent.env</code>.</p>
      {error && <p className="alert">{error}</p>}
      {allowed?.fromEnvironment && <p>Vastgezet in <code>server/.env</code>: <code>{allowed.vlans.join(', ')}</code>. Haal <code>ACTIONS_VLANS</code> daar weg om het hier in te stellen.</p>}
      {allowed && !allowed.fromEnvironment && <VlanForm allowed={allowed} onSaved={() => void reload()} />}
    </section>
  )
}
