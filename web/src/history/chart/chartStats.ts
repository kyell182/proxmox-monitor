// Latest, average and peak of a line.

import type { Sample } from './chartGeometry'

export interface SeriesStats {
  latest: number
  average: number
  peak: number
}

/** Null without samples. */
export function summarize(samples: Sample[]): SeriesStats | null {
  if (samples.length === 0) return null
  const values = samples.map((sample) => sample.value)
  return {
    latest: values[values.length - 1],
    average: values.reduce((sum, value) => sum + value, 0) / values.length,
    peak: Math.max(...values),
  }
}

/** The sample closest in time to a moment. The samples must be in time order and not empty. */
export function nearestSample(samples: Sample[], time: number): Sample {
  return samples.reduce((best, sample) => (Math.abs(sample.time - time) < Math.abs(best.time - time) ? sample : best))
}
