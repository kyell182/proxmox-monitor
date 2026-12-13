import { InfoTip } from '../../shared/InfoTip'

/** How to read the figures; nothing when there is nothing to explain. */
export function FigureHelp({ texts }: { texts: (string | false | undefined)[] }) {
  const shown = texts.filter((text): text is string => Boolean(text))
  if (shown.length === 0) return null
  return (
    <div className="info-tip-area history-chart__help">
      <InfoTip label="Uitleg bij deze cijfers">
        {shown.map((text) => <span key={text}>{text}</span>)}
      </InfoTip>
    </div>
  )
}
