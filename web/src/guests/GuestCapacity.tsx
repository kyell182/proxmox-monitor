// Small notes about what a guest was given: cores, memory, disk.

import { formatBytes, formatCount } from '../shared/formatFigures'
import type { Guest } from '../sites/site'

function Note({ text }: { text: string | null }) {
  return text ? <span className="muted meter__note">{text}</span> : null
}

export function CoresNote({ guest }: { guest: Guest }) {
  return <Note text={guest.cores ? formatCount(guest.cores, 'core') : null} />
}

/** A guest that is off uses nothing, so only what it was given is shown. */
export function MemoryNote({ guest }: { guest: Guest }) {
  if (!guest.memoryBytes) return null
  const total = formatBytes(guest.memoryBytes)
  return <Note text={guest.status === 'running' ? `${formatBytes(guest.memory * guest.memoryBytes)} van ${total}` : total} />
}

/** A VM without guest agent does not tell how full its disk is. */
export function DiskNote({ guest }: { guest: Guest }) {
  if (!guest.diskBytes) return null
  const total = formatBytes(guest.diskBytes)
  return <Note text={guest.disk > 0 ? `${formatBytes(guest.disk * guest.diskBytes)} van ${total}` : total} />
}
