const PALETTE = ['#0e9fbc', '#7c3aed', '#d97706', '#16a34a', '#db2777', '#2563eb']

export const UNTAGGED_COLOR = 'var(--neutral-line)'

/** Every VLAN keeps its own colour, so the same VLAN is recognised on every line. */
export function vlanColor(vlan: number | null): string {
  return vlan === null ? UNTAGGED_COLOR : PALETTE[vlan % PALETTE.length]
}
