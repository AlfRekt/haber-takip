// Bağımlılık eklememek için basit hash yönlendirme: #/, #/event/:id, #/congress, #/congress?ticker=X, #/merges (M10.10), #/review (M10.26)
// ve #/predictions (M10.30)
export type Route = { page: 'list' } | { page: 'event'; id: number } | { page: 'congress'; ticker?: string } | { page: 'merges' }
  | { page: 'review' } | { page: 'predictions' }

export function parseRoute(hash: string): Route {
  if (hash === '#/merges') return { page: 'merges' }
  if (hash === '#/review') return { page: 'review' }
  if (hash === '#/predictions') return { page: 'predictions' }
  if (hash === '#/congress') return { page: 'congress' }
  const c = /^#\/congress\?ticker=([A-Za-z0-9.$-]{1,20})$/.exec(hash)
  if (c) return { page: 'congress', ticker: c[1] }
  const m = /^#\/event\/(\d+)$/.exec(hash)
  return m ? { page: 'event', id: Number(m[1]) } : { page: 'list' }
}
