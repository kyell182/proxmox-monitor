// Backup jobs, and which guests have no backup.

import type { Hardware } from './hardware'

export function BackupPanel({ hardware }: { hardware: Hardware }) {
  const { backupJobs, withoutBackup, skippedBackup } = hardware
  return (
    <section className="card">
      <h2>Back-ups</h2>
      {backupJobs.length === 0 && <p className="muted">Er is geen back-upjob ingesteld.</p>}
      <ul>
        {backupJobs.map((job) => (
          <li key={job.id} className="list-row">
            <strong>{job.storage || job.id}</strong>
            <span className={job.isEnabled ? 'chip chip--accent' : 'chip chip--warn'}>{job.isEnabled ? 'aan' : 'uit'}</span>
            <span className="muted">{job.schedule}</span>
          </li>
        ))}
      </ul>
      <p className={withoutBackup.length > 0 ? 'hardware__reasons' : 'muted'}>
        {withoutBackup.length > 0 ? `In geen enkele job: ${withoutBackup.join(', ')}` : 'Alles wat een back-up moet hebben, zit in een job.'}
      </p>
      {skippedBackup.length > 0 && <p className="muted">Bewust zonder back-up (tag no-backup): {skippedBackup.join(', ')}</p>}
    </section>
  )
}
