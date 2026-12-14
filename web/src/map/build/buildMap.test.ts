import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../../sites/sampleSites'
import type { Guest, Site } from '../../sites/site'
import { buildMap } from './buildMap'
import type { GuestData, HostData } from '../mapTypes'
import { ROW_GAP } from './spread'
import { vlanColor } from '../lines/vlanColor'

const school = SAMPLE_SITES.find((site) => site.id === 'school') as Site
const homelab = SAMPLE_SITES.find((site) => site.id === 'homelab') as Site

describe('buildMap', () => {
  it('has a box for every server, bridge and guest', () => {
    const { nodes } = buildMap(school)
    expect(nodes.filter((node) => node.type === 'host')).toHaveLength(2)
    expect(nodes.filter((node) => node.type === 'bridge')).toHaveLength(2)
    expect(nodes.filter((node) => node.type === 'guest')).toHaveLength(school.guests.length)
  })

  it('plugs every guest into the bridge of its own server', () => {
    const { edges } = buildMap(school)
    const lab4 = school.guests.find((guest) => guest.name === 'student-lab-04') as Guest
    const line = edges.find((edge) => edge.target === `guest:${lab4.id}`)
    expect(line?.source).toBe('bridge:node-b/vmbr0')
    expect(line?.data?.vlan).toBe(20)
  })

  it('shows the total traffic of a guest on its line and the sum on the line of the server', () => {
    const { edges } = buildMap(homelab)
    const jellyfin = homelab.guests.find((guest) => guest.name === 'jellyfin') as Guest
    const line = edges.find((edge) => edge.target === `guest:${jellyfin.id}`)
    expect(line?.data?.bitsPerSecond).toBe(jellyfin.downloadBitsPerSecond + jellyfin.uploadBitsPerSecond)
    expect(line?.data?.rates).toEqual({ download: jellyfin.downloadBitsPerSecond, upload: jellyfin.uploadBitsPerSecond })
    const uplink = edges.find((edge) => edge.source === 'node:pve1')
    const sum = homelab.guests.reduce((total, guest) => total + guest.downloadBitsPerSecond + guest.uploadBitsPerSecond, 0)
    expect(uplink?.data?.bitsPerSecond).toBe(sum)
  })

  it('does not move traffic on the line of a stopped guest', () => {
    const { edges } = buildMap(homelab)
    const proxy = homelab.guests.find((guest) => guest.name === 'proxy') as Guest
    expect(edges.find((edge) => edge.target === `guest:${proxy.id}`)?.data?.isActive).toBe(false)
  })

  it('counts the traffic of a guest with two cards once', () => {
    const twoCards: Site = { ...homelab, guests: [{ ...homelab.guests[0], nics: [{ bridge: 'vmbr0', vlan: null, ip: null }, { bridge: 'vmbr0', vlan: 5, ip: null }] }] }
    const lines = buildMap(twoCards).edges.filter((edge) => edge.target.startsWith('guest:'))
    expect(lines.map((line) => line.data?.bitsPerSecond === null)).toEqual([false, true])
  })

  it('keeps a guest without a known bridge on the map, without a line', () => {
    const lost: Site = { ...homelab, guests: [{ ...homelab.guests[0], nics: [{ bridge: 'vmbr9', vlan: null, ip: null }] }] }
    const graph = buildMap(lost)
    expect(graph.nodes.some((node) => node.id.startsWith('guest:'))).toBe(true)
    expect(graph.edges.filter((edge) => edge.target.startsWith('guest:'))).toEqual([])
  })

  it('never lets two boxes of a column overlap', () => {
    const rows = buildMap(school).nodes.filter((node) => node.type === 'bridge').map((node) => node.position.y)
    expect(Math.abs(rows[0] - rows[1])).toBeGreaterThanOrEqual(ROW_GAP)
  })
})

describe('what the boxes tell', () => {
  const box = <Data,>(site: Site, id: string) => buildMap(site).nodes.find((node) => node.id === id)?.data as Data

  it('counts the guests that run on a server', () => {
    const host = box<HostData>(homelab, 'node:pve1')
    expect([host.runningGuests, host.totalGuests]).toEqual([4, 7])
  })

  it('shows the address and tags of a container', () => {
    const board = box<GuestData>(homelab, 'guest:h3')
    expect([board.ip, board.tags]).toEqual(['10.0.0.101', ['web']])
  })

  it('marks a guest that should run but is off as an error, and leaves the others alone', () => {
    expect(box<GuestData>(homelab, 'guest:h5').problem?.severity).toBe('error')
    expect(box<GuestData>(homelab, 'guest:h1').problem).toBeNull()
  })

  it('marks a guest with full memory as a warning', () => {
    expect(box<GuestData>(school, 'guest:s5').problem?.severity).toBe('warning')
  })
})

describe('traffic between guests', () => {
  const [first, second] = homelab.guests
  const talking: Site = {
    ...homelab,
    flows: [
      { source: first.id, target: second.id, bitsPerSecond: 1000 },
      { source: second.id, target: first.id, bitsPerSecond: 500 },
      { source: first.id, target: 'lxc/999', bitsPerSecond: 9 },
    ],
  }

  it('draws one line per pair with both directions added up, and none to unknown guests', () => {
    const lines = buildMap(talking).edges.filter((edge) => edge.type === 'flow')
    expect(lines).toHaveLength(1)
    expect(lines[0].data?.bitsPerSecond).toBe(1500)
  })

  it('leaves the lines to the bridges as they are', () => {
    const count = (site: Site) => buildMap(site).edges.filter((edge) => edge.type === 'traffic').length
    expect(count(talking)).toBe(count({ ...homelab, flows: [] }))
  })
})

describe('vlanColor', () => {
  it('gives each VLAN a stable colour and untagged its own', () => {
    expect(vlanColor(20)).toBe(vlanColor(20))
    expect(vlanColor(20)).not.toBe(vlanColor(21))
    expect(vlanColor(null)).toContain('neutral')
  })

  it('tells networks numbered in tens apart', () => {
    expect(new Set([10, 20, 30, 40, 50, 60].map(vlanColor)).size).toBe(6)
  })
})

describe('grouping and hiding', () => {
  const grouped = buildMap(school, { groupBy: 'vlan', hideStopped: false })
  const groups = grouped.nodes.filter((node) => node.type === 'guestGroup')

  it('puts every guest in a box with one line to its bridge', () => {
    const guests = grouped.nodes.filter((node) => node.type === 'guest')
    expect(guests).toHaveLength(school.guests.length)
    expect(guests.every((guest) => groups.some((group) => group.id === guest.parentId))).toBe(true)
    expect(grouped.edges.filter((edge) => edge.target.startsWith('group:'))).toHaveLength(groups.length)
    expect(grouped.edges.some((edge) => edge.target.startsWith('guest:') && edge.type === 'traffic')).toBe(false)
  })

  it('keeps the groups of the column apart', () => {
    const tops = groups.map((group) => group.position.y)
    groups.slice(1).forEach((group, index) => {
      expect(group.position.y).toBeGreaterThan(tops[index] + Number(groups[index].style?.height))
    })
  })

  it('puts a guest with a trunk card in a group of its own', () => {
    const [first, ...rest] = school.guests
    const router = { ...first, nics: [{ bridge: 'vmbr0', vlan: null, ip: null, trunks: '10;20' }] }
    const graph = buildMap({ ...school, guests: [router, ...rest] }, { groupBy: 'vlan', hideStopped: false })
    const box = graph.nodes.find((node) => node.id === `guest:${router.id}`)
    expect(box?.parentId).toContain(':Trunk')
    expect(box?.data.vlans).toEqual([{ text: 'Trunk 10 · 20', color: 'var(--accent)' }])
    expect(graph.edges.find((edge) => edge.target === box?.parentId)?.data?.isTrunk).toBe(true)
  })

  it('groups by tag as well', () => {
    const titles = buildMap(school, { groupBy: 'tag', hideStopped: false }).nodes.filter((node) => node.type === 'guestGroup').map((node) => node.data.title)
    expect(titles).toContain('Zonder tag')
  })

  it('hides guests that are off, but never one with a problem', () => {
    const names = buildMap(homelab, { groupBy: 'none', hideStopped: true }).nodes.filter((node) => node.type === 'guest').map((node) => node.id)
    const off = homelab.guests.filter((guest) => guest.status === 'stopped')
    const troubled = new Set(homelab.attention.map((item) => item.subjectId))
    expect(off.filter((guest) => names.includes(`guest:${guest.id}`))).toEqual(off.filter((guest) => troubled.has(guest.id)))
  })
})
