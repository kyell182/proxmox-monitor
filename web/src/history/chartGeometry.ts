export interface ChartArea {
  width: number
  height: number
}

export interface ChartRange {
  start: number
  end: number
}

export interface Sample {
  time: number
  value: number
}

const MINIMUM_GAP_SECONDS = 300
const GAP_IN_BLOCKS = 3
const BLOCKS_PER_RANGE = 300

/** A hole in the line is a stretch without measurements, such as a silent agent. */
export function gapSeconds(range: ChartRange): number {
  return Math.max(MINIMUM_GAP_SECONDS, ((range.end - range.start) / BLOCKS_PER_RANGE) * GAP_IN_BLOCKS)
}

function coordinate(sample: Sample, area: ChartArea, range: ChartRange, max: number): string {
  const x = ((sample.time - range.start) / (range.end - range.start)) * area.width
  const y = area.height - (Math.min(sample.value, max) / max) * area.height
  return `${x.toFixed(1)},${y.toFixed(1)}`
}

/** An SVG path for the samples, which must be in time order. Empty when there is nothing to draw. */
export function linePath(samples: Sample[], area: ChartArea, range: ChartRange, max: number): string {
  if (samples.length === 0 || max <= 0) return ''
  const gap = gapSeconds(range)
  return samples
    .map((sample, index) => {
      const startsNewLine = index === 0 || sample.time - samples[index - 1].time > gap
      return `${startsNewLine ? 'M' : 'L'}${coordinate(sample, area, range, max)}`
    })
    .join(' ')
}

/** The top of the scale: a round number just above the highest value, so the line never touches the edge. */
export function niceMax(values: number[]): number {
  const highest = Math.max(0, ...values)
  if (highest === 0) return 1
  const magnitude = 10 ** Math.floor(Math.log10(highest))
  const step = [1, 2, 5, 10].find((candidate) => candidate * magnitude >= highest)!
  return step * magnitude
}
