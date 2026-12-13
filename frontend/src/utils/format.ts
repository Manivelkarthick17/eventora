const inrFormatter = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

const eventDateFormatter = new Intl.DateTimeFormat('en-IN', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Kolkata',
})

export function formatPrice(paise: number): string {
  return inrFormatter.format(paise / 100)
}

export function formatDateTime(utcTimestamp: string): string {
  return eventDateFormatter.format(new Date(utcTimestamp))
}

export function eventHasStarted(utcTimestamp: string, now = new Date()): boolean {
  return new Date(utcTimestamp).getTime() <= now.getTime()
}
