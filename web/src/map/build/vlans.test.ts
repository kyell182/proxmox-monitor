import { describe, expect, it } from 'vitest'
import type { Nic } from '../../sites/site'
import { vlanColor } from '../lines/vlanColor'
import { vlanBadges } from './vlans'

const card = (vlan: number | null, trunks: string | null = null): Nic => ({ bridge: 'vmbr0', vlan, ip: null, trunks })

const texts = (nics: Nic[]) => vlanBadges(nics).map((badge) => badge.text)

describe('vlanBadges', () => {
  it('says nothing without a VLAN', () => {
    expect(texts([card(null)])).toEqual([])
    expect(texts([])).toEqual([])
  })

  it('gives a VLAN once, in the colour of its line', () => {
    expect(vlanBadges([card(10), card(10)])).toEqual([{ text: 'VLAN 10', color: vlanColor(10) }])
  })

  it('names every VLAN of a guest on more than one', () => {
    expect(texts([card(10), card(30)])).toEqual(['VLAN 10', 'VLAN 30'])
    expect(texts([card(null), card(30)])).toEqual(['zonder VLAN', 'VLAN 30'])
  })

  it('names what a trunk lets through', () => {
    expect(texts([card(null), card(null, '10;20')])).toEqual(['Trunk 10 · 20'])
  })
})
