// Gives the lines of one map their shared board.

import { createContext } from 'react'
import { MotionBoard } from './MotionBoard'

export const Motions = createContext(new MotionBoard())
