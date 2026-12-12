import type { AttentionItem } from '../attention/attention'
import type { Bridge, ClusterNode, Guest, GuestKind, Nic, Site, Storage } from './site'

const GIB = 1024 ** 3
const DAY = 24 * 60 * 60

function node(name: string, uptimeDays: number, cpu: number, memory: number): ClusterNode {
  return { name, isOnline: true, uptimeSeconds: uptimeDays * DAY, cpu, memory }
}

function storage(id: string, name: string, usedGiB: number, totalGiB: number): Storage {
  return { id, name, usedBytes: usedGiB * GIB, totalBytes: totalGiB * GIB }
}

function bridge(node: string, name: string, address: string | null = null): Bridge {
  return { id: `${node}/${name}`, name, node, ports: ['nic0'], address }
}

function withAddress(guest: Guest, ip: string, tags: string[] = []): Guest {
  return { ...guest, nics: guest.nics.map((card) => ({ ...card, ip })), tags }
}

function onVlan(guests: Guest[], names: string[], vlan: number): Guest[] {
  const card: Nic = { bridge: 'vmbr0', vlan, ip: null }
  return guests.map((guest) => (names.includes(guest.name) ? { ...guest, nics: [card] } : guest))
}

interface Figures {
  cpu: number
  memory: number
  disk: number
  down: number
  up: number
}

const ASLEEP: Figures = { cpu: 0, memory: 0, disk: 0, down: 0, up: 0 }

function running(id: string, name: string, node: string, figures: Figures, alwaysOn = false, kind: GuestKind = 'vm'): Guest {
  return {
    id,
    name,
    kind,
    node,
    status: 'running',
    cpu: figures.cpu,
    memory: figures.memory,
    disk: figures.disk,
    downloadBitsPerSecond: figures.down,
    uploadBitsPerSecond: figures.up,
    alwaysOn,
    nics: [{ bridge: 'vmbr0', vlan: null, ip: null }],
    tags: [],
    uptimeSeconds: 9 * DAY,
  }
}

function stopped(id: string, name: string, node: string, disk: number, alwaysOn = false): Guest {
  return { ...running(id, name, node, { ...ASLEEP, disk }, alwaysOn), status: 'stopped', uptimeSeconds: 0 }
}

type Problem = Pick<AttentionItem, 'reason' | 'severity' | 'subjectId' | 'title'>

/** The server finds the problems; these are what it would say about the sample figures. */
function withProblems(site: Omit<Site, 'attention'>, problems: Problem[]): Site {
  return { ...site, attention: problems.map((problem) => ({ ...problem, siteId: site.id, siteName: site.name, advice: '' })) }
}

const homelab = withProblems({
  id: 'homelab',
  name: 'Homelab',
  agentOnline: true,
  secondsSinceReport: 6,
  nodes: [node('pve1', 41, 0.16, 0.58)],
  storage: [storage('h-lvm', 'local-lvm', 710, 1000), storage('h-local', 'local', 24, 100)],
  bridges: [bridge('pve1', 'vmbr0', '192.168.0.249/24')],
  flows: [{ source: 'h1', target: 'h3', bitsPerSecond: 800_000 }],
  guests: [
    running('h1', 'jellyfin', 'pve1', { cpu: 0.18, memory: 0.52, disk: 0.71, down: 4_200_000, up: 38_000_000 }, true),
    running('h2', 'minecraft-server', 'pve1', { cpu: 0.34, memory: 0.78, disk: 0.44, down: 900_000, up: 2_400_000 }, true),
    withAddress(running('h3', 'gezinsbord', 'pve1', { cpu: 0.01, memory: 0.14, disk: 0.2, down: 20_000, up: 60_000 }, true, 'container'), '192.168.0.101', ['web']),
    withAddress(running('h4', 'noip-duc-updater', 'pve1', { cpu: 0.0, memory: 0.05, disk: 0.12, down: 1_000, up: 1_000 }, false, 'container'), '192.168.0.102'),
    stopped('h5', 'proxy', 'pve1', 0.3, true),
    stopped('h6', 'enterprise-networking-ch6-vm1', 'pve1', 0.4),
    stopped('h7', 'enterprise-networking-ch6-vm2', 'pve1', 0.4),
  ],
}, [{ reason: 'always_on_stopped', severity: 'error', subjectId: 'h5', title: 'proxy staat uit' }])

const school = withProblems({
  id: 'school',
  name: 'School: mechatronica',
  agentOnline: true,
  secondsSinceReport: 11,
  nodes: [node('node-a', 96, 0.38, 0.64), node('node-b', 12, 0.44, 0.71)],
  storage: [storage('s-ceph', 'ceph-pool', 3600, 8000), storage('s-files', 'fileserver-data', 1820, 2000)],
  bridges: [bridge('node-a', 'vmbr0', '10.20.0.11/24'), bridge('node-b', 'vmbr0', '10.20.0.12/24')],
  flows: [],
  guests: onVlan([
    running('s1', 'student-lab-01', 'node-a', { cpu: 0.42, memory: 0.61, disk: 0.35, down: 12_000_000, up: 3_000_000 }),
    running('s2', 'student-lab-02', 'node-a', { cpu: 0.37, memory: 0.58, disk: 0.35, down: 9_500_000, up: 2_100_000 }),
    running('s3', 'student-lab-03', 'node-a', { cpu: 0.55, memory: 0.66, disk: 0.36, down: 15_000_000, up: 4_800_000 }),
    running('s4', 'student-lab-04', 'node-b', { cpu: 0.29, memory: 0.49, disk: 0.34, down: 6_000_000, up: 1_200_000 }),
    running('s5', 'student-lab-05', 'node-b', { cpu: 0.48, memory: 0.93, disk: 0.37, down: 11_000_000, up: 2_600_000 }),
    running('s6', 'plc-simulator', 'node-b', { cpu: 0.62, memory: 0.71, disk: 0.52, down: 2_000_000, up: 2_000_000 }, true),
    running('s7', 'dhcp-dns', 'node-a', { cpu: 0.02, memory: 0.22, disk: 0.18, down: 300_000, up: 280_000 }, true, 'container'),
    running('s8', 'fileserver', 'node-b', { cpu: 0.09, memory: 0.4, disk: 0.91, down: 22_000_000, up: 31_000_000 }, true),
    stopped('s9', 'student-lab-06', 'node-a', 0.35),
    stopped('s10', 'student-lab-07', 'node-b', 0.35),
    stopped('s11', 'exam-environment', 'node-a', 0.6, true),
  ], ['student-lab-01', 'student-lab-02', 'student-lab-03', 'student-lab-04', 'student-lab-05', 'student-lab-06', 'student-lab-07'], 20),
}, [
  { reason: 'always_on_stopped', severity: 'error', subjectId: 's11', title: 'exam-environment staat uit' },
  { reason: 'storage_high', severity: 'warning', subjectId: 's-files', title: 'Opslag fileserver-data 91% vol' },
  { reason: 'memory_high', severity: 'warning', subjectId: 's5', title: 'student-lab-05: geheugen 93% vol' },
])

const customer = withProblems({
  id: 'janssen',
  name: 'Klant: Janssen Bouw',
  agentOnline: false,
  secondsSinceReport: 2 * 60 * 60 + 14 * 60,
  nodes: [node('pve-janssen', 203, 0.2, 0.6)],
  storage: [storage('c-lvm', 'local-lvm', 820, 1000)],
  bridges: [bridge('pve-janssen', 'vmbr0', '192.168.10.2/24')],
  flows: [],
  guests: [
    running('c1', 'erp-app', 'pve-janssen', { cpu: 0.21, memory: 0.67, disk: 0.58, down: 3_000_000, up: 5_000_000 }, true),
    running('c2', 'erp-database', 'pve-janssen', { cpu: 0.33, memory: 0.74, disk: 0.69, down: 2_000_000, up: 4_000_000 }, true),
    running('c3', 'fileserver', 'pve-janssen', { cpu: 0.05, memory: 0.31, disk: 0.82, down: 8_000_000, up: 9_000_000 }, true),
    stopped('c4', 'backup-target', 'pve-janssen', 0.77, true),
  ],
}, [{ reason: 'agent_offline', severity: 'error', subjectId: '', title: 'Geen meting meer ontvangen' }])

export const SAMPLE_SITES: Site[] = [homelab, school, customer]
