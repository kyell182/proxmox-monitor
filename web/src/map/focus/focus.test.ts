import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../../sites/sampleSites'
import type { Site } from '../../sites/site'
import { buildMap } from '../build/buildMap'
import { applyFocus } from './applyFocus'
import { findMatches } from './findMatches'
import { findPath } from './findPath'

const school = SAMPLE_SITES.find((site) => site.id === 'school') as Site
const graph = buildMap(school)
const lab4 = `guest:${school.guests.find((guest) => guest.name === 'student-lab-04')?.id}`

describe('findPath', () => {
  it('follows a guest up to its server and leaves the other server out', () => {
    const { nodes } = findPath(graph, [lab4])
    expect(nodes).toContain('bridge:node-b/vmbr0')
    expect(nodes).toContain('node:node-b')
    expect(nodes).not.toContain('node:node-a')
  })

  it('follows a server down to all its guests', () => {
    const { nodes } = findPath(graph, ['node:node-b'])
    const own = school.guests.filter((guest) => guest.node === 'node-b')
    expect(own.every((guest) => nodes.has(`guest:${guest.id}`))).toBe(true)
  })

  it('reaches the server of a guest inside a group, without its neighbours', () => {
    const grouped = buildMap(school, { groupBy: 'vlan', hideStopped: false })
    const { nodes } = findPath(grouped, [lab4])
    expect(nodes).toContain('node:node-b')
    expect([...nodes].filter((id) => id.startsWith('guest:'))).toEqual([lab4])
  })
})

describe('applyFocus', () => {
  it('marks the lines being looked at and fades the others', () => {
    const { edges } = applyFocus(graph, findPath(graph, [lab4]))
    const own = edges.filter((edge) => edge.target === lab4)
    expect(own.every((edge) => edge.data?.isPointed && !edge.data.isFaded)).toBe(true)
    expect(edges.some((edge) => edge.data?.isFaded && !edge.data.isPointed)).toBe(true)
  })
})

describe('findMatches', () => {
  it('finds boxes by part of a name or by tag, whatever the case', () => {
    expect(findMatches(graph.nodes, 'LAB-04')).toEqual([lab4])
    const homelab = SAMPLE_SITES.find((site) => site.id === 'homelab') as Site
    expect(findMatches(buildMap(homelab).nodes, 'WEB')).toContain('guest:h3')
    expect(findMatches(graph.nodes, '  ')).toEqual([])
  })
})

describe('applyFocus', () => {
  it('fades what is outside the focus and nothing without one', () => {
    const faded = applyFocus(graph, findPath(graph, [lab4])).nodes.filter((node) => node.className === 'map-faded')
    expect(faded.map((node) => node.id)).toContain('node:node-a')
    expect(applyFocus(graph, null)).toBe(graph)
  })
})
