import { createContext } from 'react'
import { MotionBoard } from './MotionBoard'

export const Motions = createContext(new MotionBoard())
