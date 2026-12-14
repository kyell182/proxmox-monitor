import { describe, expect, it } from 'vitest'
import { DEFAULT_LINE_STYLE, DIRECTION_COLORS } from '../style/lineStyle'
import { lineStreams } from './streams'

const line = { rates: { download: 4_000_000, upload: 4_000 }, reference: 4_000_000 }

describe('lineStreams', () => {
  it('gives download and upload each their own colour and pace', () => {
    const [down, up] = lineStreams(line, DEFAULT_LINE_STYLE)
    expect([down.color, down.level, down.isBack]).toEqual([DIRECTION_COLORS.to, 1, false])
    expect([up.color, up.level, up.isBack]).toEqual([DIRECTION_COLORS.back, 0, true])
  })

  it('leaves out a direction without traffic', () => {
    expect(lineStreams({ ...line, rates: { download: 0, upload: 10 } }, DEFAULT_LINE_STYLE).map((stream) => stream.isBack)).toEqual([true])
  })
})
