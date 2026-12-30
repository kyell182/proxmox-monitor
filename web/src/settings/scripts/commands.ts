// The command that puts the key of the monitor in a container.

function insideContainer(publicKey: string): string {
  return `mkdir -p /root/.ssh && echo '${publicKey}' >> /root/.ssh/authorized_keys`
}

/** Typed in the shell of the server itself, so that nobody has to open the container first. */
export function fromServer(vmid: number, publicKey: string): string {
  return `pct exec ${vmid} -- sh -c "${insideContainer(publicKey)}"`
}
