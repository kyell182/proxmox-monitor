import { useContext, useEffect } from 'react'
import { Motions } from './MotionContext'
import type { Track } from './track'

/** Keeps the drawing surface up to date on what moves on this line. */
export function useTrack(id: string, track: Track | null): void {
  const board = useContext(Motions)
  useEffect(() => {
    if (track) board.set(id, track)
  })
  const isShown = track !== null
  useEffect(() => () => board.remove(id), [board, id, isShown])
}
