import type { Nic } from '../../sites/site'

const BETWEEN = ' · '

/** The VLANs of a trunk card of this guest, such as `10 · 20`, or null without a trunk. */
export function trunkList(nics: Nic[]): string | null {
  const trunks = nics.flatMap((nic) => (nic.trunks ? nic.trunks.split(';') : []))
  return trunks.length > 0 ? [...new Set(trunks)].join(BETWEEN) : null
}

/** The VLANs the cards are on, such as `10 · 30`; `zonder` stands for a card without one. */
export function vlanList(nics: Nic[]): string {
  return [...new Set(nics.map((nic) => nic.vlan ?? 'zonder'))].join(BETWEEN)
}

/** What a box has to tell about its VLANs: only when one line or one group cannot show it. */
export function vlanBadge(nics: Nic[]): string | null {
  const trunk = trunkList(nics)
  if (trunk) return `Trunk ${trunk}`
  return new Set(nics.map((nic) => nic.vlan)).size > 1 ? `VLAN ${vlanList(nics)}` : null
}
