import '@fontsource/ibm-plex-sans/400.css'
import '@fontsource/ibm-plex-sans/500.css'
import '@fontsource/ibm-plex-sans/600.css'
import '@fontsource/ibm-plex-sans/700.css'
import '@fontsource/ibm-plex-mono/400.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import { followAddress } from './screens/followAddress'
import { screenTokenFrom } from './screens/screen'
import { ScreenView } from './screens/ScreenView'
import './styles/theme.css'
import './styles/base.css'
import './styles/palettes.css'
import './styles/glass.css'
import './styles/floating.css'

// A link with a screen key opens the screen itself, without login or menu.
const screenToken = screenTokenFrom(window.location.hash)
followAddress(screenToken, () => window.location.reload())

createRoot(document.getElementById('root')!).render(
  <StrictMode>{screenToken ? <ScreenView token={screenToken} /> : <App />}</StrictMode>,
)
