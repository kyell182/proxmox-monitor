// The model of the assistant.

import { ConfirmButton } from '../ConfirmButton'
import { useValue } from '../useValue'
import { deleteAi, readAi, type AiModel } from './aiApi'
import { AiForm } from './AiForm'

function FixedModel({ model }: { model: AiModel }) {
  return <p>Ingesteld in <code>server/.env</code>: model <code>{model.model}</code> op <code>{model.url}</code>. Haal <code>AI_URL</code> daar weg om het hier in te stellen.</p>
}

/** The model behind the assistant: any server that speaks the OpenAI API, such as LiteLLM or Ollama. */
export function AiSection() {
  const { value: model, error, reload } = useValue(readAi)
  return (
    <section className="card">
      <h2>Model voor de assistent</h2>
      <p className="muted">Een server met een OpenAI-compatibele API, zoals LiteLLM of Ollama. Kies een model dat gereedschap kan gebruiken. De assistent leest en stelt voor; uitvoeren doet alleen de knop van een beheerder.</p>
      {error && <p className="alert">{error}</p>}
      {model?.fromEnvironment && <FixedModel model={model} />}
      {model !== undefined && !model?.fromEnvironment && <AiForm key={model?.url ?? 'new'} model={model} onSaved={() => void reload()} />}
      {model && !model.fromEnvironment && <ConfirmButton label="Model verwijderen" question="Model verwijderen?" onConfirm={() => void deleteAi().then(reload)} />}
    </section>
  )
}
