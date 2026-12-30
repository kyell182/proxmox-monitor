// From measurements to points on the drawing.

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

/** Where the grid lines run on both axes, as a fraction of the chart. The labels on the axes use the same places. */
export const GRID_FRACTIONS = [0, 0.25, 0.5, 0.75, 1]

const MINIMUM_GAP_SECONDS = 300
const GAP_IN_BLOCKS = 3
const GAP_IN_STEPS = 2.5
const BLOCKS_PER_RANGE = 300

/** A hole in the line is a stretch without measurements, such as a silent agent. */
export function gapSeconds(range: ChartRange, samples: Sample[] = []): number {
  const usual = Math.max(MINIMUM_GAP_SECONDS, ((range.end - range.start) / BLOCKS_PER_RANGE) * GAP_IN_BLOCKS)
  // Zoomed into old history the points lie hours apart; that is their spacing, not a gap.
  if (samples.length < 3) return usual
  const spacing = Math.min(...samples.slice(1).map((sample, index) => sample.time - samples[index].time))
  return Math.max(usual, spacing * GAP_IN_STEPS)
}

function coordinate(sample: Sample, area: ChartArea, range: ChartRange, max: number): string {
  const x = ((sample.time - range.start) / (range.end - range.start)) * area.width
  const y = area.height - (Math.min(sample.value, max) / max) * area.height
  return `${x.toFixed(1)},${y.toFixed(1)}`
}

function segments(samples: Sample[], range: ChartRange): Sample[][] {
  const gap = gapSeconds(range, samples)
  return samples.reduce<Sample[][]>((groups, sample, index) => {
    if (index === 0 || sample.time - samples[index - 1].time > gap) groups.push([])
    groups[groups.length - 1].push(sample)
    return groups
  }, [])
}

/** A closed shape under the line, one per stretch without gaps, to colour the area under the line. */
export function areaPath(samples: Sample[], area: ChartArea, range: ChartRange, max: number): string {
  if (max <= 0) return ''
  return segments(samples, range)
    .map((group) => {
      const points = group.map((sample) => coordinate(sample, area, range, max))
      const [firstX] = points[0].split(',')
      const [lastX] = points[points.length - 1].split(',')
      return `M${firstX},${area.height} L${points.join(' L')} L${lastX},${area.height} Z`
    })
    .join(' ')
}

/** An SVG path for the samples, which must be in time order. Empty when there is nothing to draw. */
export function linePath(samples: Sample[], area: ChartArea, range: ChartRange, max: number): string {
  if (samples.length === 0 || max <= 0) return ''
  const gap = gapSeconds(range, samples)
  return samples
    .map((sample, index) => {
      const startsNewLine = index === 0 || sample.time - samples[index - 1].time > gap
      return `${startsNewLine ? 'M' : 'L'}${coordinate(sample, area, range, max)}`
    })
    .join(' ')
}

/** The top of the scale: a round number just above the highest value, one that splits into four round steps for the grid. */
export function niceMax(values: number[]): number {
  const highest = Math.max(0, ...values)
  if (highest === 0) return 1
  const magnitude = 10 ** Math.floor(Math.log10(highest))
  const step = [2, 4, 8, 10].find((candidate) => candidate * magnitude >= highest)!
  return step * magnitude
}
