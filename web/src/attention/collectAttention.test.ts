import { describe, expect, it } from 'vitest'
import { SAMPLE_SITES } from '../sites/sampleSites'
import { collectAttention, worstSeverity } from './collectAttention'

describe('collectAttention', () => {
  it('puts the errors of every site before the warnings', () => {
    const severities = collectAttention(SAMPLE_SITES).map((item) => item.severity)
    expect(severities.indexOf('warning')).toBeGreaterThan(severities.lastIndexOf('error'))
  })

  it('knows the worst of a list', () => {
    expect(worstSeverity(SAMPLE_SITES[0].attention)).toBe('error')
    expect(worstSeverity([])).toBeNull()
  })
})
