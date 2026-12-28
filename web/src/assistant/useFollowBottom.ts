import { useLayoutEffect, useRef, type UIEvent } from 'react'

// How close to the end still counts as reading along.
const SLACK_PIXELS = 40

/** Scrolls along while text streams in, but lets someone who scrolled up read in peace. */
export function useFollowBottom(content: unknown, messageCount: number) {
  const ref = useRef<HTMLDivElement>(null)
  const isFollowing = useRef(true)

  // A new question is always followed again.
  useLayoutEffect(() => {
    isFollowing.current = true
  }, [messageCount])

  // Before the screen is drawn, so that the text never shows one step behind.
  useLayoutEffect(() => {
    const box = ref.current
    if (box && isFollowing.current) box.scrollTop = box.scrollHeight
  }, [content, messageCount])

  function onScroll(event: UIEvent<HTMLDivElement>) {
    const box = event.currentTarget
    isFollowing.current = box.scrollHeight - box.scrollTop - box.clientHeight < SLACK_PIXELS
  }

  return { ref, onScroll }
}
