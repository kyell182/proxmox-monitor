/** Semicolons, as a Dutch spreadsheet expects. */
export const SEPARATOR = ';'

/** Lets the spreadsheet recognise the file as UTF-8. */
const BYTE_ORDER_MARK = '\uFEFF'

/** A spreadsheet runs a cell that starts like a formula. */
export const asText = (text: string) => `"${(/^[=+\-@]/.test(text) ? `'${text}` : text).replaceAll('"', '""')}"`

export function downloadCsv(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([BYTE_ORDER_MARK, text], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = name.replaceAll(/[^\w.-]+/g, '-')
  link.click()
  URL.revokeObjectURL(url)
}
