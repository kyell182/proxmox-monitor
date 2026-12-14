// No blue: the themes are mostly blue. VLAN 10, 20 and 30 get orange, pink and green.
const PALETTE = ['#0d9488', '#7c3aed', '#dc2626', '#16a34a', '#db2777', '#d97706']

export const UNTAGGED_COLOR = 'var(--neutral-line)'
export const TRUNK_COLOR = 'var(--accent)'

/** Every VLAN keeps its own colour, so the same VLAN is recognised on every line. */
export function vlanColor(vlan: number | null): string {
  // The tens count as well: networks are often numbered 10, 20, 30, which would else share colours.
  return vlan === null ? UNTAGGED_COLOR : PALETTE[(vlan + Math.floor(vlan / 10)) % PALETTE.length]
}
