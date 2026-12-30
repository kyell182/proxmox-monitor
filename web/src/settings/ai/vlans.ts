// Reading and saving the allowed VLANs.

import { request } from '../request'

export interface AllowedVlans {
  /** 0 stands for no VLAN. */
  vlans: number[]
  /** Set in server/.env, so only changed there. */
  fromEnvironment: boolean
}

const BASE = '/api/settings/vlans'
const HIGHEST_VLAN = 4094

/** Null when the monitor cannot carry out proposals itself. */
export const readVlans = () => request<AllowedVlans | null>(BASE)

export const saveVlans = (vlans: number[]) => request<AllowedVlans>(BASE, 'PUT', { vlans })

/** `0, 10 20` to numbers; null when a word is no VLAN. */
export function parseVlans(text: string): number[] | null {
  const words = text.split(/[\s,]+/).filter(Boolean)
  return words.every((word) => /^\d+$/.test(word) && Number(word) <= HIGHEST_VLAN) ? words.map(Number) : null
}
