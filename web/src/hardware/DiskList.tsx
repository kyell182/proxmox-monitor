// The disks, with the verdict of the server about each.

import { formatBytes, formatDuration } from '../shared/formatFigures'
import type { Disk, DiskLevel } from './hardware'

const LEVELS: Record<DiskLevel, { label: string; chip: string }> = {
  bad: { label: 'vervangen', chip: 'chip chip--danger' },
  watch: { label: 'in de gaten houden', chip: 'chip chip--warn' },
  good: { label: 'goed', chip: 'chip chip--accent' },
  unknown: { label: 'geen gegevens', chip: 'chip' },
}

function figures(disk: Disk): string {
  return [
    `${disk.kind.toUpperCase()} ${formatBytes(disk.sizeBytes)}`,
    disk.temperature === null ? '' : `${disk.temperature} °C`,
    disk.powerOnHours === null ? '' : `${formatDuration(disk.powerOnHours)} aan`,
    disk.lifeLeftPercent === null ? '' : `${disk.lifeLeftPercent}% levensduur over`,
  ].filter(Boolean).join(' · ')
}

function DiskRow({ disk }: { disk: Disk }) {
  const { level, reasons } = disk.verdict
  return (
    <li className={`list-row hardware__disk hardware__disk--${level}`}>
      <strong className="mono">{disk.device.replace('/dev/', '')}</strong>
      <span>{disk.model}</span>
      <span className={LEVELS[level].chip}>{LEVELS[level].label}</span>
      <span className="muted hardware__line">{figures(disk)}</span>
      <span className="muted hardware__line">Serienummer {disk.serial || 'onbekend'} · server {disk.node}</span>
      {reasons.length > 0 && <span className="hardware__line hardware__reasons">{reasons.join(', ')}</span>}
    </li>
  )
}

export function DiskList({ disks }: { disks: Disk[] }) {
  return (
    <section className="card">
      <h2>Schijven</h2>
      {disks.length === 0 && <p className="muted">Geen schijven te zien.</p>}
      <ul>{disks.map((disk) => <DiskRow key={disk.node + disk.device} disk={disk} />)}</ul>
    </section>
  )
}
