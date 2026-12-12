const BITS_PER_KILOBIT = 1_000
const KILOBITS_PER_MEGABIT = 1_000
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
  return `${(kilobits / KILOBITS_PER_MEGABIT).toFixed(1)} Mbps`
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

export function formatBytes(bytes: number): string {
  const gibibytes = bytes / 1024 ** 3
  if (gibibytes < 1024) return `${Math.round(gibibytes)} GB`
  return `${(gibibytes / 1024).toFixed(1)} TB`
}
