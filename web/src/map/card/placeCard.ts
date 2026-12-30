// Keeps a card inside the map.

export interface Size {
  width: number
  height: number
}

export interface Box extends Size {
  x: number
  y: number
}

const GAP = 14
const MARGIN = 8

function clamp(value: number, lowest: number, highest: number): number {
  return Math.max(lowest, Math.min(value, highest))
}

/** Left of the box if there is room, else right of it, and always inside the map. */
export function placeCard(box: Box, card: Size, canvas: Size): { left: number; top: number } {
  const onTheLeft = box.x - card.width - GAP
  const left = onTheLeft >= MARGIN ? onTheLeft : box.x + box.width + GAP
  const top = box.y + box.height / 2 - card.height / 2
  return { left: clamp(left, MARGIN, canvas.width - card.width - MARGIN), top: clamp(top, MARGIN, canvas.height - card.height - MARGIN) }
}
