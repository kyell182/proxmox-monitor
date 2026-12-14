import { useState } from 'react'
import type { Timeframe } from '../history'
import type { Choice } from './period'

/** The chosen period, with the ones before it so that zooming in can be undone. */
export function usePeriod(initial: Timeframe = 'day') {
  const [choices, setChoices] = useState<Choice[]>([{ preset: initial }])

  return {
    choice: choices[choices.length - 1],
    canGoBack: choices.length > 1,
    /** A choice from the buttons starts afresh. */
    choose: (choice: Choice) => setChoices([choice]),
    zoom: (choice: Choice) => setChoices((previous) => [...previous, choice]),
    back: () => setChoices((previous) => previous.slice(0, -1)),
  }
}
