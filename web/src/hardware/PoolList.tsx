// The ZFS pools.

import { Meter } from '../guests/Meter'
import { formatBytes } from '../shared/formatFigures'
import { Tip } from '../shared/Tip'
import type { Pool } from './hardware'

function PoolRow({ pool }: { pool: Pool }) {
  return (
    <li className="list-row">
      <strong>{pool.name}</strong>
      <span className={pool.health === 'ONLINE' ? 'chip chip--accent' : 'chip chip--danger'}>{pool.health}</span>
      {pool.dataErrors > 0 && <span className="chip chip--danger">{pool.dataErrors} datafouten</span>}
      {!pool.hasRedundancy && (
        <Tip text="Valt een schijf uit, dan is de pool weg."><span className="chip chip--warn">geen spiegeling</span></Tip>
      )}
      <span className="muted hardware__line">{formatBytes(pool.usedBytes)} van {formatBytes(pool.sizeBytes)} · server {pool.node}</span>
      <div className="hardware__line"><Meter label={`Pool ${pool.name}`} fraction={pool.sizeBytes ? pool.usedBytes / pool.sizeBytes : 0} /></div>
      {pool.message && <span className="muted hardware__line">{pool.message}</span>}
    </li>
  )
}

export function PoolList({ pools }: { pools: Pool[] }) {
  if (pools.length === 0) return null
  return (
    <section className="card">
      <h2>ZFS-pools</h2>
      <ul>{pools.map((pool) => <PoolRow key={`${pool.node}/${pool.name}`} pool={pool} />)}</ul>
    </section>
  )
}
