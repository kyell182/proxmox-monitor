import { request } from '../request'

export interface Limits {
  machines: number
  memoryGb: number
  cores: number
  diskGb: number
}

export interface LimitsView extends Limits {
  /** Set in server/.env, so only changed there. */
  fromEnvironment: boolean
  highest: Limits
}

export const LIMIT_FIELDS: { key: keyof Limits; label: string }[] = [
  { key: 'machines', label: 'Machines per voorstel' },
  { key: 'memoryGb', label: 'Geheugen per machine (GB)' },
  { key: 'cores', label: 'Processors per machine' },
  { key: 'diskGb', label: 'Schijf per machine (GB)' },
]

const BASE = '/api/settings/limits'

/** Null when the monitor cannot carry out proposals itself. */
export const readLimits = () => request<LimitsView | null>(BASE)

export const saveLimits = ({ machines, memoryGb, cores, diskGb }: Limits) =>
  request<LimitsView>(BASE, 'PUT', { machines, memoryGb, cores, diskGb })
