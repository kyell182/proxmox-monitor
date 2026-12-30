// The key of the monitor and the containers it could open.

import { request } from '../request'

export interface OpenableContainer {
  vmid: number
  name: string
  node: string
  /** It has the tag that opens it for scripts. */
  isOpen: boolean
}

export interface ScriptKey {
  publicKey: string
  containers: OpenableContainer[]
}

/** Fails when scripts are off, and then there is nothing to show. */
export const readScriptKey = () => request<ScriptKey>('/api/settings/script-key')
