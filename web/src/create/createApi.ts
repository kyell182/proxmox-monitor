// What the form for new machines sends and gets back.

import type { Review } from '../proposals/proposalsApi'

export type Kind = 'vm' | 'iso' | 'container' | 'clone'

export interface FixedAddress {
  /** The first one, with the size of the network: 192.168.0.50/24. */
  ip: string
  gateway: string
  /** Empty: as the server has it. */
  dns: string
}

/** A filled-in form; a recipe is the same, kept by name. Sizes left out are as the template or the server has them. */
export interface Order {
  kind: Kind
  source: string
  count: number
  name: string
  memoryMb: number | null
  /** VMs only: how far ballooning may take the memory down; null: it keeps all of it. */
  minimumMemoryMb: number | null
  cores: number | null
  diskGb: number | null
  vlan: number | null
  /** Number of the first machine; null: Proxmox picks them. */
  firstId: number | null
  tags: string[]
  start: boolean
  /** Null: DHCP, or as the template has it. Not for an ISO walked through by hand. */
  fixedAddress: FixedAddress | null
  /** Containers only. */
  nesting: boolean
  packages: string[]
  script: string
  /** Keyboard layout of a new VM; empty: as the image has it. */
  keyboard: string
  /** An ISO installs by itself. */
  auto: boolean
  /** An AI installs from an ISO without an answer file, by looking at the screen. */
  byAi: boolean
  /** With a graphical desktop, where the DVD leaves the choice. */
  desktop: boolean
  ssh: boolean
  /** What the person wants from that AI; never a password. */
  hints: string
  /** A school exercise: the errors in the script are meant. */
  exercise: boolean
}

export interface Source {
  name: string
  node: string
  memoryMb: number | null
  cores: number | null
  /** An ISO that can install by itself. */
  auto?: boolean
}

export interface Room {
  node: string
  memoryMb: number | null
  diskGb: number | null
}

export interface Options {
  vms: Source[]
  isos: Source[]
  autoInstall: boolean
  /** Whether an AI may install from an ISO. */
  screenInstall?: boolean
  /** Whether packages and a script can follow an installation by an AI. */
  screenScripts?: boolean
  containers: Source[]
  clones: Source[]
  rooms: Room[]
  storage: string
  vlans: number[]
  limits: { machines: number; memoryGb: number; cores: number; diskGb: number }
  containerScripts: boolean
  vmScripts: boolean
  /** Whether the school functions are on. */
  exercises: boolean
}

export interface Recipe {
  name: string
  order: Order
}

/** The second AI said no; each point it rejected. */
export class Blocked extends Error {
  readonly rejected: Review['judgements']

  constructor(rejected: Review['judgements']) {
    super('Afgekeurd door de controle, er is niets klaargezet.')
    this.rejected = rejected
  }
}

async function call(path: string, method: string, body?: unknown): Promise<Response> {
  const response = await fetch(`/api/create${path}`, {
    method,
    // The header tells the server that the click came from this page.
    headers: { 'X-Requested-By': 'proxmox-monitor', 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  })
  if (response.ok) return response
  const detail = (await response.json().catch(() => null))?.detail
  if (Array.isArray(detail?.rejected)) throw new Blocked(detail.rejected)
  throw new Error(typeof detail === 'string' ? detail : `De server antwoordde met status ${response.status}`)
}

/** Where the form can make machines: the Proxmox of the monitor ('') and locations with an agent. */
export interface Place {
  id: string
  name: string
}

const at = (location: string) => (location ? `?location=${encodeURIComponent(location)}` : '')

export async function fetchLocations(): Promise<Place[]> {
  const found = await (await call('/locations', 'GET')).json()
  return Array.isArray(found) ? found : []
}
export const fetchOptions = async (location = ''): Promise<Options> => (await call(at(location), 'GET')).json()
export const fetchRecipes = async (): Promise<Recipe[]> => (await call('/recipes', 'GET')).json()
export const proposeOrder = (order: Order, location = '') => call(at(location), 'POST', order)
export const keepRecipe = (name: string, order: Order) => call(`/recipes/${encodeURIComponent(name)}`, 'PUT', order)
export const removeRecipe = (name: string) => call(`/recipes/${encodeURIComponent(name)}`, 'DELETE')
