import { AttemptMessage } from '../AttemptMessage'
import { useAttempt } from '../useAttempt'
import { ConfirmButton } from '../ConfirmButton'
import { deleteWebhook, testWebhook } from './webhookApi'

/** Trying out or removing what is stored. */
export function WebhookActions({ onChanged }: { onChanged: () => void }) {
  const { message, attempt } = useAttempt()
  const test = async () => {
    await attempt(testWebhook, 'Proefbericht aangekomen.')
    onChanged()
  }
  return (
    <div className="form settings__form">
      <AttemptMessage message={message} />
      <div className="actions">
        <button type="button" className="small" onClick={() => void test()}>Proefbericht</button>
        <ConfirmButton label="Verwijderen" question="Webhook verwijderen?" onConfirm={() => void deleteWebhook().then(onChanged)} />
      </div>
    </div>
  )
}
