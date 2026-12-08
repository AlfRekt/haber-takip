import { useEffect, useState } from 'react'
import CongressTrades from './CongressTrades'
import EventDetail from './EventDetail'
import EventList from './EventList'
import MergeReview from './MergeReview'
import HumanReview from './HumanReview'
import PredictionTracking from './PredictionTracking'
import SourcesPanel from './SourcesPanel'
import './index.css'
import { parseRoute } from './route'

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
        <nav aria-label="Bölümler" className="inline-list">
          <a href="#/" aria-current={route.page === 'list' ? 'page' : undefined}>Haftalık rapor</a>{' '}
          <a href="#/congress" aria-current={route.page === 'congress' ? 'page' : undefined}>Kongre İşlemleri</a>{' '}
          <a href="#/merges" aria-current={route.page === 'merges' ? 'page' : undefined}>Birleştirme önerileri</a>{' '}
          <a href="#/review" aria-current={route.page === 'review' ? 'page' : undefined}>AI değerlendirmesi</a>{' '}
          <a href="#/predictions" aria-current={route.page === 'predictions' ? 'page' : undefined}>Tahmin takibi</a>
        </nav>
      </header>
      {route.page === 'event' ? <EventDetail key={route.id} id={route.id} />
        : route.page === 'congress' ? <CongressTrades key={route.ticker ?? ''} initialTicker={route.ticker} />
        : route.page === 'merges' ? <MergeReview />
        : route.page === 'review' ? <HumanReview />
        : route.page === 'predictions' ? <PredictionTracking />
        : <EventList />}
      <SourcesPanel />
    </main>
  )
}
