const BITS_PER_KILOBIT = 1_000
const KILOBITS_PER_MEGABIT = 1_000
const MEGABITS_PER_GIGABIT = 1_000
const SMALLEST_SHOWN_PERCENT = 1
const SECONDS_PER_MINUTE = 60
const MINUTES_PER_HOUR = 60
const HOURS_PER_DAY = 24
const DAYS_PER_YEAR = 365

export function formatPercent(fraction: number): string {
  const percent = fraction * 100
  if (percent > 0 && percent < SMALLEST_SHOWN_PERCENT) return '<1%'
  return `${Math.round(percent)}%`
}

const PRECISE_BELOW_FRACTION = 0.1

/** Like formatPercent, but with a decimal below 10%, where whole percents hide what a quiet line does. */
export function formatPercentPrecise(fraction: number): string {
  if (fraction >= PRECISE_BELOW_FRACTION) return formatPercent(fraction)
  return `${(fraction * 100).toFixed(1).replace('.', ',')}%`
}

export function formatRate(bitsPerSecond: number): string {
  if (bitsPerSecond < BITS_PER_KILOBIT) return `${Math.round(bitsPerSecond)} bps`
  const kilobits = bitsPerSecond / BITS_PER_KILOBIT
  if (kilobits < KILOBITS_PER_MEGABIT) return `${Math.round(kilobits)} kbps`
  const megabits = kilobits / KILOBITS_PER_MEGABIT
  if (megabits < MEGABITS_PER_GIGABIT) return `${megabits.toFixed(1).replace('.', ',')} Mbps`
  return `${(megabits / MEGABITS_PER_GIGABIT).toFixed(1).replace('.', ',')} Gbps`
}

/** In bits per second; download is what comes in. */
export interface Rates {
  download: number
  upload: number
}

export function formatDownload({ download }: Rates): string {
  return `↓ ${formatRate(download)}`
}

export function formatUpload({ upload }: Rates): string {
  return `↑ ${formatRate(upload)}`
}

/** Both directions together, marked so it is not taken for one of them. */
export function formatTotal({ download, upload }: Rates): string {
  return `⇅ ${formatRate(download + upload)}`
}

export function formatAge(seconds: number): string {
  const minutes = Math.floor(seconds / SECONDS_PER_MINUTE)
  if (minutes < 1) return 'zojuist'
  if (minutes < MINUTES_PER_HOUR) return `${minutes} min geleden`
  const hours = Math.floor(minutes / MINUTES_PER_HOUR)
  return `${hours} uur geleden`
}

export function formatUptime(seconds: number): string {
  const hours = Math.floor(seconds / (SECONDS_PER_MINUTE * MINUTES_PER_HOUR))
  if (hours < HOURS_PER_DAY) return `${hours} uur`
  const days = Math.floor(hours / HOURS_PER_DAY)
  return days === 1 ? '1 dag' : `${days} dagen`
}

export function formatDuration(hours: number): string {
  const days = hours / HOURS_PER_DAY
  if (days < DAYS_PER_YEAR) return formatUptime(hours * SECONDS_PER_MINUTE * MINUTES_PER_HOUR)
  return `${(days / DAYS_PER_YEAR).toFixed(1).replace('.', ',')} jaar`
}

const BYTES_PER_MEBIBYTE = 1024 ** 2
const MEBIBYTES_PER_GIBIBYTE = 1024
const GIBIBYTES_PER_TEBIBYTE = 1024
const DECIMAL_BELOW_GIBIBYTES = 10

const oneDecimal = (value: number) => value.toFixed(1).replace(/\.0$/, '').replace('.', ',')

export function formatBytes(bytes: number): string {
  const mebibytes = bytes / BYTES_PER_MEBIBYTE
  if (mebibytes < MEBIBYTES_PER_GIBIBYTE) return `${Math.round(mebibytes)} MB`
  const gibibytes = mebibytes / MEBIBYTES_PER_GIBIBYTE
  if (gibibytes < DECIMAL_BELOW_GIBIBYTES) return `${oneDecimal(gibibytes)} GB`
  if (gibibytes < GIBIBYTES_PER_TEBIBYTE) return `${Math.round(gibibytes)} GB`
  return `${oneDecimal(gibibytes / GIBIBYTES_PER_TEBIBYTE)} TB`
}

/** "1 core", "2 cores". */
export function formatCount(count: number, unit: string): string {
  return `${count} ${unit}${count === 1 ? '' : 's'}`
}
