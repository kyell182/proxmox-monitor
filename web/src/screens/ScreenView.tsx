import { useEffect, useMemo } from 'react'
import { HistoryProvider } from '../history/HistoryContext'
import { screenHistory } from './screenApi'
import { ScreenStage } from './ScreenStage'
import { useScreenData } from './useScreenData'

/** A monitor or tv: only looking, no buttons, and no login but the key in its link. */
export function ScreenView({ token }: { token: string }) {
  const { data, error } = useScreenData(token)
  const loadHistory = useMemo(() => screenHistory(token), [token])
  const name = data?.screen.name
  useEffect(() => {
    document.title = name ? `${name} · Proxmox Monitor` : 'Proxmox Monitor'
  }, [name])

  return (
    <HistoryProvider loader={loadHistory}>
      <ScreenStage data={data} error={error} />
    </HistoryProvider>
  )
}
