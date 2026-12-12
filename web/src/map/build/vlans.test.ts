import { describe, expect, it } from 'vitest'
import type { Nic } from '../../sites/site'
import { vlanBadge } from './vlans'

const card = (vlan: number | null, trunks: string | null = null): Nic => ({ bridge: 'vmbr0', vlan, ip: null, trunks })

describe('vlanBadge', () => {
  it('says nothing for one VLAN, also on two cards', () => {
    expect(vlanBadge([card(10)])).toBeNull()
    expect(vlanBadge([card(10), card(10)])).toBeNull()
    expect(vlanBadge([])).toBeNull()
  })

  it('names all VLANs of a guest on more than one', () => {
    expect(vlanBadge([card(10), card(30)])).toBe('VLAN 10 · 30')
    expect(vlanBadge([card(null), card(30)])).toBe('VLAN zonder · 30')
  })

  it('names what a trunk lets through', () => {
    expect(vlanBadge([card(null), card(null, '10;20')])).toBe('Trunk 10 · 20')
  })
})
