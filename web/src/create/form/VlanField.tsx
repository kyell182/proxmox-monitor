// Picks the VLAN, out of the ones that are allowed.

interface Props {
  vlan: number | null
  vlans: number[]
  onChange: (vlan: number | null) => void
}

export function VlanField({ vlan, vlans, onChange }: Props) {
  return (
    <label>
      VLAN (apart netwerk)
      <select value={vlan ?? ''} onChange={(event) => onChange(event.target.value === '' ? null : Number(event.target.value))}>
        <option value="">geen</option>
        {vlans.map((one) => <option key={one} value={one}>{one}</option>)}
      </select>
    </label>
  )
}
