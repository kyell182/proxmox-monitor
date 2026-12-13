import { useEffect, useRef, useState } from 'react'

/** A panel under a button. A click elsewhere or Escape closes it. */
export function useDropdown() {
  const [isOpen, setIsOpen] = useState(false)
  const frame = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    if (!isOpen) return
    const clickedElsewhere = (event: MouseEvent) => !frame.current?.contains(event.target as Node) && setIsOpen(false)
    const pressed = (event: KeyboardEvent) => event.key === 'Escape' && setIsOpen(false)
    document.addEventListener('mousedown', clickedElsewhere)
    document.addEventListener('keydown', pressed)
    return () => {
      document.removeEventListener('mousedown', clickedElsewhere)
      document.removeEventListener('keydown', pressed)
    }
  }, [isOpen])

  return { isOpen, frame, toggle: () => setIsOpen(!isOpen), close: () => setIsOpen(false) }
}
