// Bağımlılık eklememek için basit hash yönlendirme: #/, #/event/:id, #/congress ve #/congress?ticker=X
export type Route = { page: 'list' } | { page: 'event'; id: number } | { page: 'congress'; ticker?: string }

export function parseRoute(hash: string): Route {
  if (hash === '#/congress') return { page: 'congress' }
  const c = /^#\/congress\?ticker=([A-Za-z0-9.$-]{1,20})$/.exec(hash)
  if (c) return { page: 'congress', ticker: c[1] }
  const m = /^#\/event\/(\d+)$/.exec(hash)
  return m ? { page: 'event', id: Number(m[1]) } : { page: 'list' }
}
