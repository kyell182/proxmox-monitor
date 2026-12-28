/** Names that are often installed. Not every package: only used to catch a slip of the finger. */
const KNOWN = [
  'apache2', 'btop', 'build-essential', 'curl', 'docker.io', 'docker-compose', 'fail2ban', 'git', 'htop', 'mariadb-server',
  'nano', 'net-tools', 'nfs-common', 'nginx', 'nodejs', 'npm', 'openssh-server', 'php', 'php-fpm', 'postgresql', 'python3',
  'python3-pip', 'redis-server', 'rsync', 'samba', 'sudo', 'tmux', 'tree', 'ufw', 'unzip', 'vim', 'wget', 'zip',
]

const swapped = (typed: string, known: string) =>
  typed.length === known.length &&
  [...typed].some((_, index) => typed.slice(0, index) + (typed[index + 1] ?? '') + typed[index] + typed.slice(index + 2) === known)

const without = (word: string, index: number) => word.slice(0, index) + word.slice(index + 1)

const oneLetterOff = (typed: string, known: string): boolean => {
  if (Math.abs(typed.length - known.length) > 1) return false
  const [long, short] = typed.length >= known.length ? [typed, known] : [known, typed]
  if (long.length > short.length) return [...long].some((_, index) => without(long, index) === short)
  return [...long].filter((letter, index) => letter !== short[index]).length === 1
}

/** The name that was probably meant, or null when the typed one is known or nothing comes close. */
export function meantPackage(typed: string): string | null {
  if (typed.length < 3 || KNOWN.includes(typed)) return null
  return KNOWN.find((known) => swapped(typed, known)) ?? KNOWN.find((known) => oneLetterOff(typed, known)) ?? null
}
