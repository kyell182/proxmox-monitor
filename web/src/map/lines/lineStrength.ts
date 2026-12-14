/** How busy a line looks. Traffic differs by orders of magnitude, so the steps are logarithmic. */

// Also a quiet network has to show which of its lines carries more, so counting starts low.
const QUIET_BITS_PER_SECOND = 1_000
/** Tenfold steps above quiet after which a line does not get heavier, here 100 Gbps, for data centres. */
const MOST_STEPS = 8
const MOST_CARRIERS = 5
/** Seconds between two pings of a box: a calm line now and then, a busy one all the time. */
const PING = { calm: 12, busy: 1 }

function steps(bitsPerSecond: number): number {
  return Math.max(0, Math.min(Math.log10(bitsPerSecond / QUIET_BITS_PER_SECOND), MOST_STEPS))
}

const busyness = (bitsPerSecond: number) => steps(bitsPerSecond) / MOST_STEPS

export function lineWidth(bitsPerSecond: number): number {
  return bitsPerSecond > 0 ? 2 + steps(bitsPerSecond) * 0.65 : 1.5
}

/** The time a dot needs for one trip along the line: the busier, the faster. */
export function dotSeconds(bitsPerSecond: number): number {
  return 4 - steps(bitsPerSecond) * 0.35
}

/** How many dots, comets or waves are on a line at once. */
export function carriers(bitsPerSecond: number): number {
  return 1 + Math.round(busyness(bitsPerSecond) * (MOST_CARRIERS - 1))
}

/** How often a box pings: a whole number of arrivals apart, so a ping is always something coming in. */
export function pingSeconds(bitsPerSecond: number): number {
  const arrival = dotSeconds(bitsPerSecond) / carriers(bitsPerSecond)
  // Each step busier takes the same share off, so the difference shows among quiet lines too.
  const wanted = PING.calm * (PING.busy / PING.calm) ** busyness(bitsPerSecond)
  return arrival * Math.max(1, Math.round(wanted / arrival))
}

/** From 0 for a calm line to 1 for the busiest, for how bright a ping is. */
export const pingStrength = busyness
