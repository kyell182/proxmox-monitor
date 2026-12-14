/** A line of the map as points to walk along, so that placing something on it costs next to nothing. */

export interface Point {
  x: number
  y: number
}

export interface Curve {
  points: Point[]
  /** Distance along the curve up to each point. */
  lengths: number[]
}

const PARTS = 32

function cubic([a, b, c, d]: number[], t: number): number {
  const u = 1 - t
  return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d
}

/** Reads a path of the form `M x,y C x,y x,y x,y`, which every line of the map has. */
export function curveOf(path: string): Curve {
  const numbers = (path.match(/-?\d+(\.\d+)?(e-?\d+)?/g) ?? []).map(Number)
  const [xs, ys] = [0, 1].map((from) => numbers.filter((_, index) => index % 2 === from))
  const points = Array.from({ length: PARTS + 1 }, (_, index) => ({ x: cubic(xs, index / PARTS), y: cubic(ys, index / PARTS) }))
  let total = 0
  const lengths = points.map((point, index) => (total += index ? Math.hypot(point.x - points[index - 1].x, point.y - points[index - 1].y) : 0))
  return { points, lengths }
}

export const lengthOf = (curve: Curve) => curve.lengths[curve.lengths.length - 1]

/** The point at a share of the way, and the direction the line runs there. */
export function pointAt({ points, lengths }: Curve, share: number): Point & { angle: number } {
  const wanted = share * lengths[lengths.length - 1]
  const next = Math.max(1, lengths.findIndex((length) => length >= wanted))
  const [from, to] = [points[next - 1], points[next]]
  const part = (wanted - lengths[next - 1]) / (lengths[next] - lengths[next - 1] || 1)
  return { x: from.x + (to.x - from.x) * part, y: from.y + (to.y - from.y) * part, angle: Math.atan2(to.y - from.y, to.x - from.x) }
}
