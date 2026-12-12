import { beforeEach, describe, expect, it } from 'vitest'
import { forgetPositions, loadPositions, savePositions } from './storedPositions'

describe('storedPositions', () => {
  beforeEach(() => localStorage.clear())

  it('remembers positions per site', () => {
    savePositions('a', { 'guest:1': { x: 5, y: 6 } })
    expect(loadPositions('a')['guest:1']).toEqual({ x: 5, y: 6 })
    expect(loadPositions('b')).toEqual({})
  })

  it('survives broken stored data', () => {
    localStorage.setItem('proxmox-monitor:map2:a', '{not json')
    expect(loadPositions('a')).toEqual({})
  })

  it('forgets positions on request', () => {
    savePositions('a', { x: { x: 1, y: 1 } })
    forgetPositions('a')
    expect(loadPositions('a')).toEqual({})
  })
})
