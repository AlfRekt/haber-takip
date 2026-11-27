// Bağımlılık eklememek için basit hash yönlendirme: #/ ve #/event/:id
export function parseRoute(hash: string): { page: 'list' } | { page: 'event'; id: number } {
  const m = /^#\/event\/(\d+)$/.exec(hash)
  return m ? { page: 'event', id: Number(m[1]) } : { page: 'list' }
}
