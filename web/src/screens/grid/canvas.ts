/** The screens a layout can be made for. The same keys are in server/screens/model.py. */
export const CANVASES = [
  { key: '1920x1080', label: 'Full HD-tv (1920 × 1080)' },
  { key: '3840x2160', label: '4K-tv (3840 × 2160)' },
  { key: '1280x720', label: 'Kleine tv (1280 × 720)' },
  { key: '2560x1440', label: 'Monitor (2560 × 1440)' },
  { key: '1920x1200', label: 'Monitor (1920 × 1200)' },
  { key: '3440x1440', label: 'Breedbeeld (3440 × 1440)' },
  { key: '1080x1920', label: 'Staande tv (1080 × 1920)' },
] as const

export type CanvasKey = (typeof CANVASES)[number]['key']

export interface Size {
  width: number
  height: number
}

export const FULL_HD: CanvasKey = '1920x1080'

export function canvasSize(key: CanvasKey = FULL_HD): Size {
  const [width, height] = key.split('x').map(Number)
  return { width, height }
}
