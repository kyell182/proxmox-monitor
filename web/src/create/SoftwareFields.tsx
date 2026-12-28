import { useState } from 'react'
import type { Order } from './createApi'
import { splitPackages } from './order'
import { PackageHints } from './PackageHints'

interface Props {
  order: Order
  onChange: (changes: Partial<Order>) => void
}

/** What has to be on it: package names, and a script for anything more. */
export function SoftwareFields({ order, onChange }: Props) {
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
      {hasScript && (
        <textarea aria-label="Eigen script" rows={5} spellCheck={false} value={order.script} onChange={(event) => onChange({ script: event.target.value })} />
      )}
    </>
  )
}
