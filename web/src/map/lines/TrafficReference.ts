import { createContext } from 'react'
import { referenceRate } from './lineStrength'

/** The traffic the lines of one map are compared with. */
export const TrafficReference = createContext(referenceRate([]))
