import type { Box } from '../shortestEnds'

const MARGIN = 2
const CORNER = 14
/** A box never lights up more often than this, or a busy map flickers. */
const LEAST_SECONDS = 3
const SHARE_LIT = 0.35

/** A soft edge around a box that lights up as something arrives, every few times a whole trip has ended. */
export function ArrivalGlow({ box, color, tripSeconds }: { box: Box; color: string; tripSeconds: number }) {
  const seconds = tripSeconds * Math.ceil(LEAST_SECONDS / tripSeconds)
  return (
    <rect x={box.x - MARGIN} y={box.y - MARGIN} width={box.width + 2 * MARGIN} height={box.height + 2 * MARGIN} rx={CORNER}
      fill="none" stroke={color} strokeWidth={2 * MARGIN} opacity={0}>
      <animate attributeName="opacity" values="0.55;0;0" keyTimes={`0;${SHARE_LIT};1`} dur={`${seconds}s`} repeatCount="indefinite" />
    </rect>
  )
}
