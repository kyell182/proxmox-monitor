import type { Connection, ConnectionInput } from './connectionsApi'

/** The fields as they are typed: the addresses as one text, one per line. */
export interface ConnectionFields extends Omit<ConnectionInput, 'urls'> {
  addresses: string
}

export function fieldsFor(connection: Connection | null): ConnectionFields {
  return {
    name: connection?.name ?? '',
    addresses: connection?.urls.join('\n') ?? '',
    tokenId: connection?.tokenId ?? '',
    tokenSecret: '',
    caPem: connection?.caPem ?? '',
    alwaysOnTag: connection?.alwaysOnTag ?? 'always-on',
  }
}

export function toInput({ addresses, ...fields }: ConnectionFields): ConnectionInput {
  return { ...fields, urls: addresses.split(/[\s,]+/).filter(Boolean) }
}
