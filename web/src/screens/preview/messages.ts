import type { ScreenSettings } from '../screen'

/** The address inside the preview window on the settings page. */
export const PREVIEW_HASH = '#voorbeeld'

/** From the settings page to the preview: what to show. */
export interface ShowMessage {
  type: 'screen-preview:show'
  screen: ScreenSettings
  page: number
}

/** From the preview back: it is listening, and this many pages there are. */
export type PreviewReply = { type: 'screen-preview:ready' } | { type: 'screen-preview:pages'; count: number }
