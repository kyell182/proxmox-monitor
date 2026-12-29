// Only the Latin letters; a name in another script falls back to the font of the system.
import '@fontsource/ibm-plex-sans/latin-400.css'
import '@fontsource/ibm-plex-sans/latin-ext-400.css'
import '@fontsource/ibm-plex-sans/latin-500.css'
import '@fontsource/ibm-plex-sans/latin-ext-500.css'
import '@fontsource/ibm-plex-sans/latin-600.css'
import '@fontsource/ibm-plex-sans/latin-ext-600.css'
import '@fontsource/ibm-plex-sans/latin-700.css'
import '@fontsource/ibm-plex-sans/latin-ext-700.css'
import '@fontsource/ibm-plex-mono/latin-400.css'
import '@fontsource/ibm-plex-mono/latin-ext-400.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import { followAddress } from './screens/followAddress'
import { TV_PATH } from './screens/pairing/tvPath'
import { TvScreen } from './screens/pairing/TvScreen'
import { PREVIEW_HASH } from './screens/preview/messages'
import { PreviewScreen } from './screens/preview/PreviewScreen'
import { screenTokenFrom } from './screens/screen'
import { ScreenView } from './screens/ScreenView'
import { applyTheme } from './shell/useTheme'
import './styles/theme.css'
import './styles/base.css'
import './styles/controls.css'
import './styles/surfaces.css'
import './styles/palettes.css'
import './styles/glass.css'
import './styles/floating.css'

// A link with a screen key opens the screen itself, without login or menu.
const screenToken = screenTokenFrom(window.location.hash)
followAddress(screenToken, () => window.location.reload())

// The preview on the settings page is this same program in a window of its own.
function content() {
  if (window.location.hash === PREVIEW_HASH) return <PreviewScreen />
  if (window.location.pathname.replace(/\/$/, '') === TV_PATH) return <TvScreen />
  return screenToken ? <ScreenView token={screenToken} /> : <App />
}

applyTheme()
createRoot(document.getElementById('root')!).render(<StrictMode>{content()}</StrictMode>)
