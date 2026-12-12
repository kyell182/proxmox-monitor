import { dotSeconds, lineWidth } from './lineStrength'

const PARTS = [0, 0.5]

/** Dots that travel along a line while there is traffic on it. */
export function MovingDots({ path, color, bitsPerSecond }: { path: string; color: string; bitsPerSecond: number }) {
  const seconds = dotSeconds(bitsPerSecond)
  return (
    <>
      {PARTS.map((part) => (
        <circle key={part} className="map-moving-dot" r={lineWidth(bitsPerSecond) / 2 + 1.5} fill={color}>
          <animateMotion dur={`${seconds}s`} begin={`-${part * seconds}s`} repeatCount="indefinite" path={path} />
        </circle>
      ))}
    </>
  )
}
