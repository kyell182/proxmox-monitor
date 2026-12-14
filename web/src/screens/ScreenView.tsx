import { useEffect, useMemo } from 'react'
import { HistoryProvider } from '../history/HistoryContext'
import { INVALID_LINK, screenHistory, screenLines } from './screenApi'
import { ScreenStage } from './ScreenStage'
import { useReloadOnNewVersion } from './update/useReloadOnNewVersion'
import { useScreenData } from './useScreenData'

/** A monitor or tv: only looking, no buttons, and no login but the key in its link. */
export function ScreenView({ token, onRevoked }: { token: string; onRevoked?: () => void }) {
  const { data, error } = useScreenData(token)
  const loadHistory = useMemo(() => screenHistory(token), [token])
  const loadLines = useMemo(() => screenLines(token), [token])
  const name = data?.screen.name
  useReloadOnNewVersion()
  useEffect(() => {
    document.title = name ? `${name} · Proxmox Monitor` : 'Proxmox Monitor'
  }, [name])
  useEffect(() => {
    if (error === INVALID_LINK) onRevoked?.()
  }, [error, onRevoked])

  return (
    <HistoryProvider loader={loadHistory} linesLoader={loadLines}>
      <ScreenStage data={data} error={error} />
    </HistoryProvider>
  )
}
