// Bağımlılık eklememek için basit hash yönlendirme: #/, #/event/:id ve #/congress
export type Route = { page: 'list' } | { page: 'event'; id: number } | { page: 'congress' }

export function parseRoute(hash: string): Route {
  if (hash === '#/congress') return { page: 'congress' }
  const m = /^#\/event\/(\d+)$/.exec(hash)
  return m ? { page: 'event', id: Number(m[1]) } : { page: 'list' }
}
