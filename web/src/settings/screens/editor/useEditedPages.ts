import { useState } from 'react'
import { emptyPage, freeSpot, newBlock } from '../../../screens/grid/arrange'
import { needsSite } from '../../../screens/grid/blocks'
import type { Block, BlockKind, ScreenPage } from '../../../screens/screen'

/** Which page and block are being worked on, and the changes to them. */
export function useEditedPages(pages: ScreenPage[], onChange: (pages: ScreenPage[]) => void, firstSite: string) {
  const [chosenPage, setPage] = useState(0)
  const [selected, setSelected] = useState<string | null>(null)
  const page = Math.min(chosenPage, pages.length - 1)
  const blocks = pages[page]?.blocks ?? []
  const setBlocks = (next: Block[]) => onChange(pages.map((entry, index) => (index === page ? { ...entry, blocks: next } : entry)))

  return {
    page,
    blocks,
    block: blocks.find((entry) => entry.id === selected) ?? null,
    selected,
    select: setSelected,
    setPage,
    setBlocks,
    change: (changes: Partial<Block>) => setBlocks(blocks.map((entry) => (entry.id === selected ? { ...entry, ...changes } : entry))),
    remove: (id: string) => setBlocks(blocks.filter((entry) => entry.id !== id)),
    /** False when the page has no room left. */
    add(kind: BlockKind): boolean {
      const place = freeSpot(blocks)
      if (!place) return false
      const made = newBlock(kind, place, needsSite(kind) ? firstSite : '')
      setBlocks([...blocks, made])
      setSelected(made.id)
      return true
    },
    addPage() {
      onChange([...pages, emptyPage()])
      setPage(pages.length)
    },
    removePage: () => onChange(pages.filter((_, index) => index !== page)),
  }
}
