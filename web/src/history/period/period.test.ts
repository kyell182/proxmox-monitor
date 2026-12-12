import { describe, expect, it } from 'vitest'
import { describeStep, refusal, resolve, timeframeFor, within, zoomRange, zoomOut } from './period'

const NOW = 2_000_000_000
const HOUR = 3600
const DAY = 24 * HOUR

describe('the period', () => {
  it('asks Proxmox for the finest series that reaches the start', () => {
    expect(timeframeFor(NOW - HOUR, NOW)).toBe('hour')
    expect(timeframeFor(NOW - 2 * HOUR, NOW)).toBe('day')
    expect(timeframeFor(NOW - 3 * DAY, NOW)).toBe('week')
    expect(timeframeFor(NOW - 200 * DAY, NOW)).toBe('year')
  })

  it('keeps an own period and takes a fixed one up to now', () => {
    const custom = { start: NOW - 3 * DAY, end: NOW - 2 * DAY }
    expect(resolve({ custom }, NOW)).toEqual({ range: custom, timeframe: 'week', name: 'eigen periode' })
    expect(resolve({ preset: 'day' }, NOW)).toEqual({ range: { start: NOW - DAY, end: NOW }, timeframe: 'day', name: 'laatste dag' })
  })

  it('refuses what cannot be shown', () => {
    expect(refusal({ start: NOW - HOUR, end: NOW - 2 * HOUR }, NOW)).toMatch(/einde/)
    expect(refusal({ start: NOW + HOUR, end: NOW + 2 * HOUR }, NOW)).toMatch(/toekomst/)
    expect(refusal({ start: NOW - 400 * DAY, end: NOW }, NOW)).toMatch(/jaar/)
    expect(refusal({ start: NaN, end: NOW }, NOW)).toMatch(/Vul/)
    expect(refusal({ start: NOW - HOUR, end: NOW }, NOW)).toBeNull()
  })

  it('widens a tiny zoom and keeps only what falls inside', () => {
    expect(zoomRange(1000, 1060)).toEqual({ start: 730, end: 1330 })
    expect(within([{ time: 1 }, { time: 5 }, { time: 9 }], { start: 2, end: 9 })).toEqual([{ time: 5 }, { time: 9 }])
  })

  it('zooms out around the middle, without going past now or beyond a year', () => {
    expect(zoomOut({ start: NOW - 3 * DAY, end: NOW - 2 * DAY }, NOW)).toEqual({ start: NOW - 3.5 * DAY, end: NOW - 1.5 * DAY })
    expect(zoomOut({ start: NOW - DAY, end: NOW }, NOW)).toEqual({ start: NOW - 2 * DAY, end: NOW })
    expect(zoomOut({ start: NOW - 300 * DAY, end: NOW }, NOW)).toEqual({ start: NOW - 365 * DAY, end: NOW })
    expect(zoomOut({ start: NOW - 365 * DAY, end: NOW }, NOW)).toBeNull()
  })

  it('says how far apart the measurements are', () => {
    expect(describeStep([{ time: 0 }, { time: 60 }, { time: 600 }])).toBe('een meetpunt per minuut')
    expect(describeStep([{ time: 0 }, { time: 1800 }, { time: 3600 }])).toBe('een meetpunt per 30 minuten')
    expect(describeStep([{ time: 0 }])).toBeNull()
  })
})
