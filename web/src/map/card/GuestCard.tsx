// The info card of a guest.

import { formatPercent, formatRate, formatUptime } from '../../shared/formatFigures'
import { tagLabel, tagsOf } from '../../tags/readTags'
import type { Guest, Site } from '../../sites/site'
import { findProblems } from '../boxes/boxProblems'
import { trunkList, vlanList } from '../build/vlans'
import { FactList } from './FactList'
import { CardHead } from './CardHead'
import { CardProblems } from './CardProblems'
import { peersOf } from './cardFacts'

const SHOWN_PEERS = 4

function GuestPeers({ site, guest }: { site: Site; guest: Guest }) {
  const peers = peersOf(site, guest).slice(0, SHOWN_PEERS)
  const nothing = site.flows.length === 0 ? 'Niet gemeten op deze locatie.' : 'Nu met geen andere VM of container.'
  return (
    <div>
      <h3>Praat met</h3>
      {peers.length === 0 && <p className="muted">{nothing}</p>}
      <ul>
        {peers.map((peer) => <li key={peer.id}>{peer.name} <span className="muted">{formatRate(peer.bitsPerSecond)}</span></li>)}
      </ul>
    </div>
  )
}

function guestRows(guest: Guest): [string, string | null][] {
  const isRunning = guest.status === 'running'
  const addresses = guest.nics.flatMap((nic) => (nic.ip ? [nic.ip] : []))
  const trunk = trunkList(guest.nics)
  const isTagged = guest.nics.some((nic) => nic.vlan !== null)
  return [
    ['Server', guest.node],
    ['Staat aan', isRunning ? formatUptime(guest.uptimeSeconds) : null],
    ['Verkeer in', isRunning ? formatRate(guest.downloadBitsPerSecond) : null],
    ['Verkeer uit', isRunning ? formatRate(guest.uploadBitsPerSecond) : null],
    // Proxmox reports 0 for a VM without guest agent, which would read as an empty disk.
    ['Schijf', guest.disk > 0 ? `${formatPercent(guest.disk)} vol` : 'onbekend'],
    ['IP-adres', addresses.join(', ') || null],
    ['VLAN', trunk ? `trunk ${trunk}` : isTagged ? vlanList(guest.nics) : null],
    // The box leaves out what does not fit; here they are all.
    ['Tags', tagsOf(guest).map((tag) => tagLabel(tag).text).join(', ') || null],
  ]
}

export function GuestCard({ site, guest }: { site: Site; guest: Guest }) {
  const kind = guest.kind === 'vm' ? 'VM' : 'Container'
  return (
    <>
      <CardHead name={guest.name} state={`${kind} · ${guest.status === 'running' ? 'aan' : 'uit'}`} />
      <CardProblems problem={findProblems(site).guest(guest.id)} />
      <FactList rows={guestRows(guest)} />
      {guest.status === 'running' && <GuestPeers site={site} guest={guest} />}
    </>
  )
}
