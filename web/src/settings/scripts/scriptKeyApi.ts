import { request } from '../request'

/** Fails when scripts are off, and then there is nothing to show. */
export const readScriptKey = () => request<{ publicKey: string }>('/api/settings/script-key')
