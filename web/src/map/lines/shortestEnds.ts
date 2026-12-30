// On which sides of two boxes a line starts and ends.

import { Position } from '@xyflow/react'

export interface Box {
  x: number
  y: number
  width: number
  height: number
}

export interface LineEnds {
  sourceX: number
  sourceY: number
  sourcePosition: Position
  targetX: number
  targetY: number
  targetPosition: Position
}

// Boxes with at least this much room between them are beside each other: a line then has space to curve.
const ROOM_BESIDE = 80
const LABEL_FROM_SIDE = 80
const LABEL_FROM_END = 40

const OUTWARD = {
  [Position.Left]: [-1, 0],
  [Position.Right]: [1, 0],
  [Position.Top]: [0, -1],
  [Position.Bottom]: [0, 1],
} as const

function middleOfSide(box: Box, side: Position): [number, number] {
  const [right, down] = OUTWARD[side]
  return [box.x + (box.width * (1 + right)) / 2, box.y + (box.height * (1 + down)) / 2]
}

/** The sides of two boxes that face each other: beside each other when there is room, else above and below. */
function facingSides(source: Box, target: Box): [Position, Position] {
  const rightward = target.x + target.width / 2 - (source.x + source.width / 2)
  const downward = target.y + target.height / 2 - (source.y + source.height / 2)
  const isBeside = Math.abs(rightward) - (source.width + target.width) / 2 >= ROOM_BESIDE
  const isStacked = Math.abs(downward) > (source.height + target.height) / 2
  if (isBeside || !isStacked) return rightward >= 0 ? [Position.Right, Position.Left] : [Position.Left, Position.Right]
  return downward >= 0 ? [Position.Bottom, Position.Top] : [Position.Top, Position.Bottom]
}

/** Where the line between two boxes leaves the one and reaches the other. */
export function shortestEnds(source: Box, target: Box): LineEnds {
  const [sourcePosition, targetPosition] = facingSides(source, target)
  const [sourceX, sourceY] = middleOfSide(source, sourcePosition)
  const [targetX, targetY] = middleOfSide(target, targetPosition)
  return { sourceX, sourceY, sourcePosition, targetX, targetY, targetPosition }
}

/** Close to the box the line points at, so the labels of one bridge do not pile up; never past halfway. */
export function labelSpot({ sourceX, sourceY, targetX, targetY, targetPosition }: LineEnds): { x: number; y: number } {
  const [right, down] = OUTWARD[targetPosition]
  const x = targetX + right * Math.min(LABEL_FROM_SIDE, Math.abs(targetX - sourceX) / 2)
  const y = targetY + down * Math.min(LABEL_FROM_END, Math.abs(targetY - sourceY) / 2)
  return { x, y }
}
