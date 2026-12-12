/** How busy a line looks. Traffic differs by orders of magnitude, so the steps are logarithmic. */

const QUIET_BITS_PER_SECOND = 100_000
/** Tenfold steps above quiet after which a line does not get heavier, here 100 Mbps. */
const MOST_STEPS = 3

function steps(bitsPerSecond: number): number {
  return Math.max(0, Math.min(Math.log10(bitsPerSecond / QUIET_BITS_PER_SECOND), MOST_STEPS))
}

export function lineWidth(bitsPerSecond: number): number {
  return bitsPerSecond > 0 ? 2 + steps(bitsPerSecond) * 1.5 : 1.5
}

/** The time a dot needs for one trip along the line: the busier, the faster. */
export function dotSeconds(bitsPerSecond: number): number {
  return 3.6 - steps(bitsPerSecond) * 0.7
}
