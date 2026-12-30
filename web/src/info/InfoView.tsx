// The Info tab of a location.

import type { Guest } from '../sites/site'
import { GoodToKnow } from './GoodToKnow'
import { TagList } from './TagList'
import './info.css'

export function InfoView({ guests }: { guests: Guest[] }) {
  return (
    <>
      <TagList guests={guests} />
      <GoodToKnow />
    </>
  )
}
