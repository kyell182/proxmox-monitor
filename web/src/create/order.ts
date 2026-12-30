// What is filled in on the form, its starting values and what is sent of it.

import type { Kind, Options, Order, Source } from './createApi'

export const KINDS: { kind: Kind; label: string; source: string }[] = [
  { kind: 'vm', label: 'Linux-VM', source: 'Kant-en-klaar systeem (cloud-image)' },
  { kind: 'iso', label: 'Vanaf ISO', source: 'ISO' },
  { kind: 'container', label: 'Container', source: 'Besturingssysteem' },
  { kind: 'clone', label: 'Kopie', source: 'Sjabloon' },
]

const SIZES: Record<Kind, Pick<Order, 'memoryMb' | 'cores' | 'diskGb'>> = {
  vm: { memoryMb: 2048, cores: 2, diskGb: 10 },
  iso: { memoryMb: 2048, cores: 2, diskGb: 20 },
  container: { memoryMb: 1024, cores: 1, diskGb: 8 },
  clone: { memoryMb: null, cores: null, diskGb: null },
}

export const emptyOrder = (kind: Kind): Order => ({ kind, source: '', count: 1, name: '', vlan: null, minimumMemoryMb: null, firstId: null, tags: [], fixedAddress: null, start: true, nesting: true, packages: [], script: '', keyboard: kind === 'vm' || kind === 'iso' ? 'be' : '', auto: kind === 'iso', byAi: false, desktop: false, ssh: false, hints: '', exercise: false, ...SIZES[kind] })

export const sourcesOf = (options: Options, kind: Kind): Source[] =>
  ({ vm: options.vms, iso: options.isos, container: options.containers, clone: options.clones })[kind]

/** The chosen source, or the first one when the chosen one is not (or no longer) there. */
export const chosenSource = (options: Options, order: Order): Source | undefined => {
  const sources = sourcesOf(options, order.kind)
  return sources.find((source) => source.name === order.source) ?? sources[0]
}

export const splitPackages = (text: string): string[] => text.toLowerCase().split(/[\s,]+/).filter(Boolean)

export interface Fit {
  fits: boolean
  text: string
}

const inGb = (megabytes: number) => `${Math.round(megabytes / 102.4) / 10}`.replace('.', ',')

/** Whether it still fits, as far as can be told; the server checks it again. */
export function fitOf(options: Options, order: Order, source: Source): Fit | null {
  const room = options.rooms.find((one) => one.node === source.node)
  if (!room) return null
  const memory = order.start ? order.count * (order.memoryMb ?? source.memoryMb ?? 0) : 0
  const disk = order.count * (order.diskGb ?? 0)
  const parts: string[] = []
  if (disk && room.diskGb !== null) parts.push(`${disk} van ${room.diskGb} GB schijf op ${options.storage}`)
  if (memory && room.memoryMb !== null) parts.push(`${inGb(memory)} van ${inGb(room.memoryMb)} GB geheugen`)
  if (parts.length === 0) return null
  const fits = (room.diskGb === null || disk <= room.diskGb) && (room.memoryMb === null || memory <= room.memoryMb)
  return { fits, text: `${fits ? 'Past' : 'Past niet'}: ${parts.join(', ')}` }
}
