import { describe, expect, it } from 'vitest'
import { DEFAULT_LINE_STYLE } from '../style/lineStyle'
import { lineStreams } from './streams'

const line = { rates: { download: 100, upload: 50 }, bitsPerSecond: 150, color: 'grey', isColored: false }

describe('lineStreams', () => {
  it('sends the dots one way in the colour of the line', () => {
    expect(lineStreams(line, DEFAULT_LINE_STYLE)).toEqual([{ color: 'grey', bitsPerSecond: 150, isBack: false }])
  })

  it('shows both directions of a comet in the chosen colours', () => {
    const streams = lineStreams(line, { ...DEFAULT_LINE_STYLE, motion: 'comets', colorBack: '#000000' })
    expect(streams.map((stream) => [stream.bitsPerSecond, stream.isBack])).toEqual([[100, false], [50, true]])
    expect(streams[1].color).toBe('#000000')
  })

  it('keeps the colour of a VLAN line', () => {
    const streams = lineStreams({ ...line, color: 'orange', isColored: true }, { ...DEFAULT_LINE_STYLE, motion: 'comets', colorTo: '#000000' })
    expect(streams.map((stream) => stream.color)).toEqual(['orange', 'orange'])
  })
})
