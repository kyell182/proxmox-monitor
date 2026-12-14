/** How busy a line looks: compared with the busiest machine of the map, so what stands out is seen at once. */

// Below this a whole network is quiet, and its busiest line may not look busy.
const LEAST_REFERENCE_BITS = 1_000_000
/** Tenfold steps below the busiest at which a line looks as calm as it gets. */
const DECADES = 3
const MOST_CARRIERS = 5
/** Seconds between two pings of a box: a calm line now and then, a busy one all the time. */
const PING = { calm: 12, busy: 1 }

/** What the lines of a map are compared with, in bits per second. */
export function referenceRate(rates: number[]): number {
  return Math.max(LEAST_REFERENCE_BITS, ...rates)
}

/** From 0 for a calm line to 1 for one as busy as the busiest. */
export function level(bitsPerSecond: number, reference: number): number {
  if (bitsPerSecond <= 0) return 0
  return Math.max(0, Math.min(1, 1 + Math.log10(bitsPerSecond / reference) / DECADES))
}

/** The movement is drawn under the lines, so a line that moves has to let it through. */
export function lineOpacity({ isVlan, isActive, isMoving }: { isVlan: boolean; isActive: boolean; isMoving: boolean }): number {
  if (isVlan) return isMoving ? 0.7 : 0.9
  if (!isActive) return 0.35
  return isMoving ? 0.3 : 0.6
}

export function lineWidth(busy: number): number {
  return 1.5 + busy * 5.5
}

/** The time a dot needs for one trip along the line: the busier, the faster. */
export function dotSeconds(busy: number): number {
  return 4 - busy * 2.8
}

/** How many dots, comets or waves are on a line at once. */
export function carriers(busy: number): number {
  return 1 + Math.round(busy * (MOST_CARRIERS - 1))
}

/** How often a box pings: a whole number of arrivals apart, so a ping is always something coming in. */
export function pingSeconds(busy: number): number {
  const arrival = dotSeconds(busy) / carriers(busy)
  // Each step busier takes the same share off, so the difference shows among quiet lines too.
  const wanted = PING.calm * (PING.busy / PING.calm) ** busy
  return arrival * Math.max(1, Math.round(wanted / arrival))
}
