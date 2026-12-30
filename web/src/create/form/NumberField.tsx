// An own CT or VM number.

import type { Kind } from '../createApi'

const LABELS: Record<Kind, string> = { container: 'CT-nummer', vm: 'VM-nummer', iso: 'VM-nummer', clone: 'Nummer' }
const LOWEST = 100
const HIGHEST = 999999999

interface Props {
  kind: Kind
  count: number
  firstId: number | null
  onChange: (firstId: number | null) => void
}

export function NumberField({ kind, count, firstId, onChange }: Props) {
  return (
    <>
      <label>
        {count > 1 ? `Eerste ${LABELS[kind]}` : LABELS[kind]}
        <input type="number" min={LOWEST} max={HIGHEST} placeholder="vanzelf" value={firstId ?? ''}
          onChange={(event) => onChange(event.target.value ? Number(event.target.value) : null)} />
      </label>
      {firstId !== null && count > 1 && <p className="muted">De volgende machines krijgen de nummers erna.</p>}
    </>
  )
}
