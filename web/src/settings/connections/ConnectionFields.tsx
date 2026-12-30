// The fields of a Proxmox connection.

import type { ChangeEvent } from 'react'
import type { ConnectionFields as Fields } from './formFields'

interface ConnectionFieldsProps {
  fields: Fields
  isNew: boolean
  onChange: (changes: Partial<Fields>) => void
}

function CertificateField({ fields, onChange }: Omit<ConnectionFieldsProps, 'isNew'>) {
  const readFile = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) onChange({ caPem: await file.text() })
  }
  return (
    <>
      <label>
        Certificaat van Proxmox (bestand /etc/pve/pve-root-ca.pem, leeg bij een officieel certificaat)
        <textarea className="mono" value={fields.caPem} placeholder="-----BEGIN CERTIFICATE-----" onChange={(event) => onChange({ caPem: event.target.value })} />
      </label>
      <label className="inline">
        Of kies het bestand
        <input type="file" accept=".pem,.crt,.cer" onChange={readFile} />
      </label>
    </>
  )
}

export function ConnectionFields({ fields, isNew, onChange }: ConnectionFieldsProps) {
  return (
    <>
      <div className="form-grid">
        <label>Naam<input required value={fields.name} placeholder="Kantoor" onChange={(event) => onChange({ name: event.target.value })} /></label>
        <label>Token-id<input required value={fields.tokenId} placeholder="monitor@pve!web" onChange={(event) => onChange({ tokenId: event.target.value })} /></label>
        <label>
          Token-geheim
          <input type="password" autoComplete="new-password" required={isNew} value={fields.tokenSecret} placeholder={isNew ? '' : 'leeg = niet wijzigen'} onChange={(event) => onChange({ tokenSecret: event.target.value })} />
        </label>
        <label>Tag voor "altijd aan"<input value={fields.alwaysOnTag} onChange={(event) => onChange({ alwaysOnTag: event.target.value })} /></label>
      </div>
      <label>
        Adres (bij een cluster: op elke regel een andere node, als reserve)
        <textarea className="mono" required value={fields.addresses} placeholder="https://192.168.1.10:8006" onChange={(event) => onChange({ addresses: event.target.value })} />
      </label>
      <CertificateField fields={fields} onChange={onChange} />
    </>
  )
}
