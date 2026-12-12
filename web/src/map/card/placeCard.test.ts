import { describe, expect, it } from 'vitest'
import { placeCard } from './placeCard'

const canvas = { width: 1000, height: 500 }
const card = { width: 280, height: 200 }

describe('placeCard', () => {
  it('sits left of a box that has room there', () => {
    expect(placeCard({ x: 700, y: 200, width: 220, height: 80 }, card, canvas)).toEqual({ left: 406, top: 140 })
  })

  it('moves to the right of a box at the left edge', () => {
    expect(placeCard({ x: 20, y: 200, width: 220, height: 80 }, card, canvas).left).toBe(254)
  })

  it('stays inside the map at the top and the bottom', () => {
    expect(placeCard({ x: 700, y: 0, width: 220, height: 80 }, card, canvas).top).toBe(8)
    expect(placeCard({ x: 700, y: 480, width: 220, height: 80 }, card, canvas).top).toBe(292)
  })
})
