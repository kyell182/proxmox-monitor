import { describe, expect, it } from 'vitest'
import { METRICS } from '../metrics'
import { toCsv } from './toCsv'

const line = (name: string, samples: { time: number; value: number }[]) => ({ key: name, name, slot: 0, isDashed: false, samples })

describe('toCsv', () => {
  it('puts each line in its own column, with empty cells where it has no measurement', () => {
    const csv = toCsv([line('web', [{ time: 0, value: 0.125 }, { time: 60, value: 0.5 }]), line('=db', [{ time: 60, value: 1 }])], METRICS[0])
    const rows = csv.split('\r\n')
    expect(rows[0]).toBe(`Tijd;"web (%)";"'=db (%)"`)
    expect(rows[1]).toMatch(/^\d{4}-\d{2}-\d{2} \d{2}:\d{2};12,50;$/)
    expect(rows[2].endsWith(';50,00;100,00')).toBe(true)
  })
})
