// Packages and a script for new machines.

import { useState } from 'react'
import type { Order } from '../createApi'
import { splitPackages } from '../order'
import { PackageHints } from './PackageHints'
import { ScriptFile } from './ScriptFile'

interface Props {
  order: Order
  onChange: (changes: Partial<Order>) => void
  /** Whether a script may be marked as an exercise with errors. */
  canExercise: boolean
}

/** What has to be on it: package names, and a script for anything more. */
export function SoftwareFields({ order, onChange, canExercise }: Props) {
  // As typed; the order keeps the names that are in it.
  const [text, setText] = useState(order.packages.join(' '))
  const [hasScript, setHasScript] = useState(order.script !== '')

  function type(next: string) {
    setText(next)
    onChange({ packages: splitPackages(next) })
  }

  function toggleScript(checked: boolean) {
    setHasScript(checked)
    if (!checked) onChange({ script: '' })
  }

  function readScript(script: string) {
    setHasScript(true)
    onChange({ script })
  }

  return (
    <>
      <label>
        Pakketten
        <input value={text} placeholder="bv. nginx git htop" autoComplete="off"
          onChange={(event) => type(event.target.value)} />
      </label>
      <PackageHints packages={order.packages} onFix={(wrong, right) => type(order.packages.map((name) => (name === wrong ? right : name)).join(' '))} />
      <label className="create__check">
        <input type="checkbox" checked={hasScript} onChange={(event) => toggleScript(event.target.checked)} />
        Eigen script (draait als root, na de pakketten)
      </label>
      <ScriptFile onRead={readScript} />
      <p className="muted">Eerst wordt de machine gemaakt en gestart, daarna komen de pakketten en het script erop.</p>
      {hasScript && (
        <textarea aria-label="Eigen script" rows={5} spellCheck={false} value={order.script} onChange={(event) => onChange({ script: event.target.value })} />
      )}
      {hasScript && canExercise && (
        <label className="create__check">
          <input type="checkbox" checked={order.exercise} onChange={(event) => onChange({ exercise: event.target.checked })} />
          Oefening met bewuste fouten (de controle-AI keurt die niet af)
        </label>
      )}
    </>
  )
}
