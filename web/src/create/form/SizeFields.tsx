import { useState } from 'react'
import type { Options, Order, Source } from '../createApi'

interface Props {
  order: Order
  source: Source
  options: Options
  onChange: (changes: Partial<Order>) => void
}

const numberOr = (text: string) => (text === '' ? null : Number(text))

const toMb = (gb: string) => (gb === '' ? null : Math.round(Number(gb) * 1024))
const toGb = (mb: number) => Math.round((mb / 1024) * 1000) / 1000

interface MemoryProps {
  memoryMb: number | null
  maxGb: number
  isOptional: boolean
  fromSource: number | null | undefined
  onChange: (memoryMb: number | null) => void
}

/** Keeps what was typed: writing the rounded megabytes back would turn 0,2 into 0,2001953125 while typing. */
function MemoryField({ memoryMb, maxGb, isOptional, fromSource, onChange }: MemoryProps) {
  const [typed, setTyped] = useState('')
  // A preset or another kind of machine changes the size from outside; then that is shown.
  const shown = toMb(typed) === memoryMb ? typed : memoryMb === null ? '' : toGb(memoryMb)
  return (
    <label>
      Geheugen (GB)
      <input type="number" min={0.125} max={maxGb} step="any" required={!isOptional} value={shown}
        placeholder={fromSource ? `${toGb(fromSource)}` : ''}
        onChange={(event) => { setTyped(event.target.value); onChange(toMb(event.target.value)) }} />
    </label>
  )
}

/** How big every machine becomes. A copy may leave a size empty, to keep that of the template. */
export function SizeFields({ order, source, options: { limits, vlans }, onChange }: Props) {
  const isClone = order.kind === 'clone'
  return (
    <div className="create__grid">
      <MemoryField memoryMb={order.memoryMb} maxGb={limits.memoryGb} isOptional={isClone} fromSource={source.memoryMb}
        onChange={(memoryMb) => onChange({ memoryMb })} />
      <label>
        Processors
        <input type="number" min={1} max={limits.cores} required={!isClone} value={order.cores ?? ''} placeholder={`${source.cores ?? ''}`}
          onChange={(event) => onChange({ cores: numberOr(event.target.value) })} />
      </label>
      {!isClone && (
        <>
          <label>
            Schijf (GB)
            <input type="number" min={order.kind === 'vm' ? 5 : 2} max={limits.diskGb} required value={order.diskGb ?? ''}
              onChange={(event) => onChange({ diskGb: numberOr(event.target.value) })} />
          </label>
          <label>
            VLAN
            <select value={order.vlan ?? ''} onChange={(event) => onChange({ vlan: numberOr(event.target.value) })}>
              <option value="">geen</option>
              {vlans.map((vlan) => <option key={vlan} value={vlan}>{vlan}</option>)}
            </select>
          </label>
        </>
      )}
    </div>
  )
}
