// DHCP or a fixed address for new machines.

import type { FixedAddress } from '../createApi'

interface Props {
  fixed: FixedAddress | null
  count: number
  isCopy?: boolean
  onChange: (fixed: FixedAddress | null) => void
}

const EMPTY: FixedAddress = { ip: '', gateway: '', dns: '' }

export function AddressFields({ fixed, count, isCopy, onChange }: Props) {
  const change = (changes: Partial<FixedAddress>) => onChange({ ...EMPTY, ...fixed, ...changes })
  return (
    <>
      <label>
        Adres
        <select value={fixed ? 'fixed' : 'dhcp'} onChange={(event) => onChange(event.target.value === 'fixed' ? EMPTY : null)}>
          <option value="dhcp">{isCopy ? 'Zoals het sjabloon' : 'Automatisch (DHCP)'}</option>
          <option value="fixed">Vast adres</option>
        </select>
      </label>
      {fixed && (
        <>
          <div className="create__grid">
            <label>
              {count > 1 ? 'Eerste adres' : 'IP-adres'}
              <input required value={fixed.ip} placeholder="192.168.0.50/24" autoComplete="off" onChange={(event) => change({ ip: event.target.value.trim() })} />
            </label>
            <label>
              Gateway (je router)
              <input required value={fixed.gateway} placeholder="192.168.0.1" autoComplete="off" onChange={(event) => change({ gateway: event.target.value.trim() })} />
            </label>
            <label>
              DNS-server
              <input value={fixed.dns} placeholder="zoals de server" autoComplete="off" onChange={(event) => change({ dns: event.target.value.trim() })} />
            </label>
          </div>
          <p className="proposal__warning">Kies adressen buiten het DHCP-bereik van je router, anders kan een ander toestel hetzelfde adres krijgen.</p>
          {count > 1 && <p className="muted">De volgende machines krijgen de adressen erna.</p>}
        </>
      )}
    </>
  )
}
