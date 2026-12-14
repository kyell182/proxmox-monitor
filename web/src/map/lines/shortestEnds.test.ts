import { Position } from '@xyflow/react'
import { describe, expect, it } from 'vitest'
import { labelSpot, shortestEnds, type Box } from './shortestEnds'

const box = (x: number, y: number): Box => ({ x, y, width: 200, height: 100 })
const bridge = box(400, 400)

const sides = (target: Box) => {
  const ends = shortestEnds(bridge, target)
  return [ends.sourcePosition, ends.targetPosition]
}

describe('shortestEnds', () => {
  it('connects boxes beside each other on their sides, however far down', () => {
    expect(sides(box(800, 1200))).toEqual([Position.Right, Position.Left])
    expect(sides(box(0, 100))).toEqual([Position.Left, Position.Right])
  })

  it('connects boxes above and below each other on top and bottom', () => {
    expect(sides(box(420, 0))).toEqual([Position.Top, Position.Bottom])
    expect(sides(box(420, 800))).toEqual([Position.Bottom, Position.Top])
  })

  it('starts and ends in the middle of a side', () => {
    expect(shortestEnds(bridge, box(400, 800))).toMatchObject({ sourceX: 500, sourceY: 500, targetX: 500, targetY: 800 })
  })

  it('puts the label outside the box the line points at', () => {
    expect(labelSpot(shortestEnds(bridge, box(800, 400)))).toEqual({ x: 720, y: 450 })
    expect(labelSpot(shortestEnds(bridge, box(400, 800)))).toEqual({ x: 500, y: 760 })
  })
})
