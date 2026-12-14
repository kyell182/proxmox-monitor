import { useContext } from 'react'
import { LineStyleContext } from '../style/LineStyleContext'
import { prefersStill } from './prefersStill'

/** Whether something is drawn moving under a line that has traffic. */
export function useIsMoving(isActive: boolean): boolean {
  const { motion } = useContext(LineStyleContext).style
  return isActive && motion !== 'none' && !prefersStill()
}
