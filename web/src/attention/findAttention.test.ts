import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../sites/sampleSites'
import { findAttention } from './findAttention'

const [homelab, school, customer] = SAMPLE_SITES

describe('findAttention', () => {
  it('reports a stopped always-on guest as an error', () => {
    const items = findAttention([homelab])
    expect(items.map((item) => item.subjectName)).toEqual(['proxy'])
    expect(items[0].severity).toBe('error')
  })

  it('does not report a stopped guest that may be off', () => {
    const names = findAttention([homelab]).map((item) => item.subjectName)
    expect(names).not.toContain('enterprise-networking-ch6-vm1')
  })

  it('warns about full memory and full storage', () => {
    const reasons = findAttention([school]).map((item) => `${item.subjectName}:${item.reason}`)
    expect(reasons).toContain('student-lab-05:memory_high')
    expect(reasons).toContain('fileserver-data:storage_high')
  })

  it('reports a node that is down as an error', () => {
    const [firstNode, ...otherNodes] = homelab.nodes
    const withDownNode = { ...homelab, nodes: [{ ...firstNode, isOnline: false }, ...otherNodes] }
    const down = findAttention([withDownNode]).find((item) => item.reason === 'node_offline')
    expect(down?.subjectName).toBe('pve1')
    expect(down?.severity).toBe('error')
  })

  it('reports only the silence of a site without agent', () => {
    const items = findAttention([customer])
    expect(items.map((item) => item.reason)).toEqual(['agent_offline'])
  })

  it('puts errors before warnings', () => {
    const severities = findAttention(SAMPLE_SITES).map((item) => item.severity)
    expect(severities.indexOf('warning')).toBeGreaterThan(severities.lastIndexOf('error'))
  })
})
