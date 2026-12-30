// The storages of a location.

import { Meter } from '../guests/Meter'
import { formatBytes } from '../shared/formatFigures'
import type { Storage } from '../sites/site'
import { storageFraction } from '../sites/summarizeSite'

function StorageRow({ storage }: { storage: Storage }) {
  return (
    <tr>
      <td><strong>{storage.name}</strong></td>
      <td><Meter label={`Opslag ${storage.name}`} fraction={storageFraction(storage)} /></td>
      <td className="mono">{formatBytes(storage.usedBytes)} van {formatBytes(storage.totalBytes)}</td>
    </tr>
  )
}

export function StorageList({ storage }: { storage: Storage[] }) {
  return (
    <section className="card" aria-labelledby="storage-title">
      <h2 id="storage-title">Opslag</h2>
      <div className="table-scroll">
        <table className="guest-table">
          <thead>
            <tr><th>Naam</th><th>Gebruikt</th><th>Ruimte</th></tr>
          </thead>
          <tbody>{storage.map((item) => <StorageRow key={item.id} storage={item} />)}</tbody>
        </table>
      </div>
    </section>
  )
}
