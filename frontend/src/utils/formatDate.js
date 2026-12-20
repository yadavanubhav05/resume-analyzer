// Render an ISO 8601 UTC timestamp in the viewer's local time zone.
export function formatDate(isoString) {
  return new Date(isoString).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}
