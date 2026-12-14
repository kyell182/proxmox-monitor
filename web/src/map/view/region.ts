/**
 * The part of the map somebody zoomed in on, as its middle and how wide it is in map units.
 * That way it is the same on a screen of another size.
 */
export interface MapRegion {
  cx: number
  cy: number
  width: number
}

interface Viewport {
  x: number
  y: number
  zoom: number
}

interface Pane {
  width: number
  height: number
}

export function toRegion({ x, y, zoom }: Viewport, pane: Pane): MapRegion {
  return { cx: (pane.width / 2 - x) / zoom, cy: (pane.height / 2 - y) / zoom, width: pane.width / zoom }
}

export function toViewport({ cx, cy, width }: MapRegion, pane: Pane): Viewport {
  const zoom = pane.width / width
  return { x: pane.width / 2 - cx * zoom, y: pane.height / 2 - cy * zoom, zoom }
}
