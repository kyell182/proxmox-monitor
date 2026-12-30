// The Hardware tab of a location.

import { BackupPanel } from './BackupPanel'
import { DiskList } from './DiskList'
import { FailedTasks } from './FailedTasks'
import type { Hardware } from './hardware'
import { PoolList } from './PoolList'
import { ServerFacts } from './ServerFacts'
import './hardware.css'

export function HardwareView({ hardware }: { hardware: Hardware | null | undefined }) {
  if (!hardware) return <p className="muted">Nog niet uitgelezen. Dit gebeurt op de achtergrond en duurt een halve minuut na het starten.</p>
  return (
    <>
      <DiskList disks={hardware.disks} />
      <PoolList pools={hardware.pools} />
      <BackupPanel hardware={hardware} />
      <ServerFacts nodes={hardware.nodes} />
      <FailedTasks tasks={hardware.failedTasks} />
    </>
  )
}
