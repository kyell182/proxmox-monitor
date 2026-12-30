// Small or large AI window.

import { useState } from 'react'

const STORAGE_KEY = 'ai-panel-large'

/** Whether the panel takes most of the window, remembered in this browser. */
export function usePanelSize() {
  const [isLarge, setIsLarge] = useState(() => localStorage.getItem(STORAGE_KEY) === 'yes')

  function toggleSize() {
    localStorage.setItem(STORAGE_KEY, isLarge ? 'no' : 'yes')
    setIsLarge(!isLarge)
  }

  return { isLarge, toggleSize }
}
