const PALETTE = ['#0e9fbc', '#7c3aed', '#d97706', '#16a34a', '#db2777', '#2563eb']

export const UNTAGGED_COLOR = 'var(--neutral-line)'
export const TRUNK_COLOR = 'var(--accent)'

/** Every VLAN keeps its own colour, so the same VLAN is recognised on every line. */
export function vlanColor(vlan: number | null): string {
  // The tens count as well: networks are often numbered 10, 20, 30, which would else share colours.
  return vlan === null ? UNTAGGED_COLOR : PALETTE[(vlan + Math.floor(vlan / 10)) % PALETTE.length]
}
