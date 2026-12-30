// Words for the VLANs of network cards.

import type { Nic } from '../../sites/site'
import { TRUNK_COLOR, vlanColor } from '../lines/vlanColor'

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

export interface VlanBadge {
  text: string
  color: string
}

/** The VLAN badges of a box, each in the colour of its line. Without a VLAN there is nothing to tell. */
export function vlanBadges(nics: Nic[]): VlanBadge[] {
  const trunk = trunkList(nics)
  if (trunk) return [{ text: `Trunk ${trunk}`, color: TRUNK_COLOR }]
  const vlans = [...new Set(nics.map((nic) => nic.vlan))]
  if (vlans.every((vlan) => vlan === null)) return []
  return vlans.map((vlan) => ({ text: vlan === null ? 'zonder VLAN' : `VLAN ${vlan}`, color: vlanColor(vlan) }))
}
