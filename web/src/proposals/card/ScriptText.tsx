// Shows a script or its output.

interface Props {
  title: string
  text: string
}

/** A script or what it printed, in full and as plain text. */
export function ScriptText({ title, text }: Props) {
  return (
    <figure className="proposal__script">
      {title && <figcaption>{title}</figcaption>}
      <pre>{text}</pre>
    </figure>
  )
}
