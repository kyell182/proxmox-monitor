// The list of accounts that is shown once.

import { asText, downloadCsv, SEPARATOR } from '../../shared/csv'
import type { Account, Proposal } from '../proposalsApi'

const HEADER = ['Machine', 'IP-adres', 'Gebruiker', 'Wachtwoord']

/** The passwords the monitor made. It does not keep them: this is the only time they are shown. */
export function AccountList({ accounts, results }: { accounts: Account[]; results: Proposal['results'] }) {
  const rows = accounts.map(({ machine, username, password }) =>
    [machine, results.find((result) => result.name === machine)?.address ?? '', username, password])
  const csv = [HEADER, ...rows].map((row) => row.map(asText).join(SEPARATOR)).join('\r\n')
  return (
    <div className="accounts">
      <p className="proposal__warning">Download de lijst nu: de monitor bewaart de wachtwoorden niet en na herladen zijn ze weg.</p>
      <div className="accounts__scroll">
        <table>
          <thead><tr>{HEADER.map((title) => <th key={title}>{title}</th>)}</tr></thead>
          <tbody>{rows.map((row) => <tr key={row[0]}>{row.map((cell, index) => <td key={index}>{cell || '…'}</td>)}</tr>)}</tbody>
        </table>
      </div>
      <button type="button" className="small" onClick={() => downloadCsv('accounts.csv', csv)}>Download de lijst (CSV)</button>
    </div>
  )
}
