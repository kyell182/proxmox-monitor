import type { Options, Order, Source } from './createApi'

interface Props {
  order: Order
  source: Source
  options: Options
  onChange: (changes: Partial<Order>) => void
}

const numberOr = (text: string) => (text === '' ? null : Number(text))

/** How big every machine becomes. A copy may leave a size empty, to keep that of the template. */
export function SizeFields({ order, source, options: { limits, vlans }, onChange }: Props) {
  const isClone = order.kind === 'clone'
  const memoryGb = order.memoryMb === null ? '' : order.memoryMb / 1024
  return (
    <div className="create__grid">
      <label>
        Geheugen (GB)
        <input type="number" min={0.5} max={limits.memoryGb} step={0.5} required={!isClone} value={memoryGb}
          placeholder={source.memoryMb ? `${source.memoryMb / 1024}` : ''}
          onChange={(event) => onChange({ memoryMb: event.target.value === '' ? null : Math.round(Number(event.target.value) * 1024) })} />
      </label>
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
