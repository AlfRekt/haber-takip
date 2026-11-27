import { useEffect, useState } from 'react'
import EventDetail from './EventDetail'
import EventList from './EventList'
import SourcesPanel from './SourcesPanel'
import './index.css'

// Bağımlılık eklememek için basit hash yönlendirme: #/ ve #/event/:id
export function parseRoute(hash: string): { page: 'list' } | { page: 'event'; id: number } {
  const m = /^#\/event\/(\d+)$/.exec(hash)
  return m ? { page: 'event', id: Number(m[1]) } : { page: 'list' }
}

export default function App() {
  const [hash, setHash] = useState(window.location.hash)
  useEffect(() => {
    const on = () => setHash(window.location.hash)
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  const route = parseRoute(hash)

  return (
    <main>
      <header>
        <h1>Piyasa İstihbarat</h1>
        <p className="muted">Haftalık Piyasa Raporu · Bu uygulama yatırım tavsiyesi vermez.</p>
      </header>
      {route.page === 'event' ? <EventDetail key={route.id} id={route.id} /> : <EventList />}
      <SourcesPanel />
    </main>
  )
}
