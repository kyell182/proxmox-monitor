import type { Proposal } from '../proposalsApi'
import { ReviewList } from '../review/ReviewList'
import { RunProgress } from './RunProgress'
import { ScriptText } from './ScriptText'

/** Everything that will happen and, afterwards, what came of it. */
export function ProposalDetails({ proposal, rows }: { proposal: Proposal; rows: [string, string][] }) {
  // A series stops at the first failure; the rest never got a result.
  const skipped = proposal.state === 'failed' ? proposal.names.filter((name) => !proposal.results.some((result) => result.name === name)) : []
  return (
    <>
      <dl>
        {rows.map(([label, value], index) => (
          <div key={index}><dt>{label}</dt><dd>{value}</dd></div>
        ))}
      </dl>
      {proposal.script && <ScriptText title="Script: lees dit voor je goedkeurt" text={proposal.script} />}
      {proposal.warnings.map((warning) => <p key={warning} className="proposal__warning">{warning}</p>)}
      {proposal.review && <ReviewList review={proposal.review} />}
      {proposal.results.map((result, index) => (
        <div key={index}>
          <p className={result.ok ? undefined : 'proposal__warning'}>{result.ok ? '✓' : '✗'} {result.name} {result.vmid} {result.message}{result.address && ` Adres: ${result.address}.`}</p>
          {result.console && (
            <a className="proposal__console" href={result.console} target="_blank" rel="noreferrer">Console van {result.name} openen</a>
          )}
          {result.output && (
            <details className="proposal__output">
              <summary>Uitvoer van {result.name}</summary>
              <ScriptText title="" text={result.output} />
            </details>
          )}
        </div>
      ))}
      {proposal.state === 'running' && <RunProgress proposal={proposal} />}
      {skipped.length > 0 && <p className="proposal__warning">De reeks stopte bij deze fout. Niet uitgevoerd: {skipped.join(', ')}.</p>}
    </>
  )
}
