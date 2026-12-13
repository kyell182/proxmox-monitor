/** The subscription of this browser at its push service. The worker is only installed once it is asked for. */
import { addDevice, removeDevice } from './pushApi'

/** Browsers only offer this over https (or on localhost); an iPhone only to an app on the home screen. */
export const canReceive = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window

export async function currentSubscription(): Promise<PushSubscription | null> {
  const registration = await navigator.serviceWorker.getRegistration()
  return (await registration?.pushManager.getSubscription()) ?? null
}

function keyBytes(publicKey: string) {
  const plain = atob(publicKey.replace(/-/g, '+').replace(/_/g, '/'))
  return Uint8Array.from(plain, (letter) => letter.charCodeAt(0))
}

export async function subscribe(publicKey: string): Promise<void> {
  if ((await Notification.requestPermission()) !== 'granted') {
    throw new Error('De browser mag geen meldingen tonen. Sta ze toe bij de instellingen van deze site.')
  }
  await navigator.serviceWorker.register('/sw.js')
  const registration = await navigator.serviceWorker.ready
  const subscription = await registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(publicKey) })
  await addDevice(subscription.toJSON())
}

export async function unsubscribe(subscription: PushSubscription): Promise<void> {
  await removeDevice(subscription.endpoint)
  await subscription.unsubscribe()
}
