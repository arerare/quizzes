export function fmt(s) {
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

// Accepts "m:ss" or a bare number of minutes; falls back to `fallback`, minimum 10s.
export function parseLimit(text, fallback) {
  const m = text.trim().match(/^(\d+)(?::([0-5]?\d))?$/)
  const value = m ? Number(m[1]) * 60 + Number(m[2] ?? 0) : NaN
  return Math.max(10, Number.isFinite(value) ? value : fallback)
}
