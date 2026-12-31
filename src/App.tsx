import { useEffect, useState, lazy, Suspense, useRef } from 'react'
import {
  BookOpen,
  CalendarCheck,
  CarFront,
  CheckCircle2,
  History,
  LayoutDashboard,
  Plus,
  Settings,
  X,
  MessageCircleQuestion,
  LockKeyhole,
} from 'lucide-react'
import Vehicle from './components/Vehicle'
import {referenceById,references} from './vehicle/reference'
import { SaveProblem, failure, type Actions, type ModalState, type Page } from './components/common'
import { initialBook, readBook, saveBook, authenticate, type LogState } from './data/store'
import { partIds, type PartId } from './data/catalog'
import type { Book } from './data/maintenance'
import Dashboard from './components/Dashboard'
import Guide from './components/Guide'
import Plan from './components/Plan'
import ServiceLog from './components/ServiceLog'

const Dialogs = lazy(() => import('./components/Dialogs'))
const Chat = lazy(() => import('./components/Chat'))
const links = [
  ['vehicle', 'Vehicle', CarFront],
  ['dashboard', 'Dashboard', LayoutDashboard],
  ['plan', 'Plan', CalendarCheck],
  ['log', 'Service log', History],
  ['guide', 'Guide', BookOpen],
] as const

function route() {
  const [tab, selected,view] = location.hash.slice(1).split('/')
  const page = links.find(([id]) => tab === id)?.[0] ?? 'vehicle'
  const part = partIds.find((id) => id === selected) ?? null
  const photo = page==='vehicle'&&selected==='compare'?(referenceById(view)??references[0]):undefined
  return { page, part, photo }
}
export default function App() {
  const [{ page, part, photo }, setRoute] = useState(route)
  const [modal, setModal] = useState<ModalState | null>(null)
  const [data, setData] = useState<LogState>(() => ({
    book: initialBook(),
    version: -1,
    backend: 'cloud',
    owner: false,
  }))
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState<{ message: string; error?: boolean }>()
  const saving = useRef(false)
  const [viewed, setViewed] = useState(page === 'vehicle')
  const { book, version } = data
  useEffect(() => {
    let canceled = false
    readBook()
      .then((state) => {
        if (!canceled) setData(state)
      })
      .catch(() => {
        if (!canceled)
          setNotice({
            error: true,
            message: 'Showing the included history. Reload to reconnect to your log.',
          })
      })
    const update = () => {
      const next = route()
      setRoute(next)
      if (next.page === 'vehicle') setViewed(true)
      setModal(null)
      window.scrollTo({ top: 0 })
    }
    window.addEventListener('hashchange', update)
    // A tapped reminder reuses the open tab.
    const follow = (e: MessageEvent) => {
      if (typeof e.data?.hash === 'string') location.hash = e.data.hash
    }
    navigator.serviceWorker?.addEventListener('message', follow)
    return () => {
      canceled = true
      window.removeEventListener('hashchange', update)
      navigator.serviceWorker?.removeEventListener('message', follow)
    }
  }, [])
  useEffect(() => {
    if (!notice || notice.error) return
    const timer = setTimeout(() => setNotice(undefined), 3800)
    return () => clearTimeout(timer)
  }, [notice])
  const actions: Actions = {
    dialog(next) {
      setProblem('')
      if (
        !data.owner &&
        ((next.name === 'entry' && !next.entry) || next.name === 'import' || next.name === 'tracking')
      ) {
        setModal({ name: 'access' })
      } else setModal(next)
    },
    backend: data.backend,
    owner: data.owner,
    async authenticate(file) {
      const latest = await authenticate(file)
      setData(latest)
      setModal(null)
      setNotice({ message: file ? 'Owner editing enabled' : 'Signed out' })
    },
    busy: busy || version < 0,
    close: () => {
      if (!saving.current) setModal(null)
    },
    goto(page, id) {
      location.hash = page + (id ? '/' + id : '')
      setModal(null)
    },
    async save(book, message) {
      if (saving.current || version < 0) return false
      if (!data.owner && modal?.name === 'settings') {
        setData({ ...data, book: { ...data.book, settings: book.settings } })
        setNotice({ message: 'Appearance updated for this tab' })
        setModal(null)
        return true
      }
      saving.current = true
      setProblem('')
      setBusy(true)
      try {
        const next = await saveBook(book, data)
        setData({ ...data, book, version: next })
        setNotice({ message })
        setModal(null)
        return true
      } catch (error) {
        if (modal) setProblem(failure(error))
        else setNotice({ message: failure(error), error: true })
        return false
      } finally {
        saving.current = false
        setBusy(false)
      }
    },
  }
  const services = { book, actions }
  return (
    <>
      <header className="topbar">
        <a className="brand" href="#vehicle">
          <img src="/roadbook.svg" alt="" />
          Roadbook
        </a>
        <nav aria-label="Main navigation">
          {links.map(([id, label, Icon]) => (
            <a key={id} href={'#' + id} aria-current={id === page ? 'page' : undefined}>
              <Icon />
              <span>{label}</span>
            </a>
          ))}
        </nav>
        <div className="tools">
          <button
            className="ask-history"
            aria-label="Ask Roadbook"
            title="Ask about service history"
            onClick={() => actions.dialog({ name: 'chat' })}
          >
            <MessageCircleQuestion />
            <span>Ask</span>
          </button>
          <button
            className="primary log-button"
            onClick={() => actions.dialog({ name: 'entry', part: part ?? undefined })}
          >
            {data.owner ? <Plus /> : <LockKeyhole />}
            <span>Log service</span>
          </button>
          <button
            className="icon"
            title="Settings"
            aria-label="Settings"
            onClick={() => actions.dialog({ name: 'settings' })}
          >
            <Settings />
          </button>
        </div>
      </header>
      {viewed && (
        <Vehicle {...services} photo={photo} active={page === 'vehicle'} part={page === 'vehicle' ? part : null} />
      )}
      {page === 'dashboard' && <Dashboard {...services} />}
      {page === 'plan' && <Plan key={part} {...services} part={part} ready={version >= 0} />}
      {page === 'log' && <ServiceLog key={part} {...services} part={part} />}
      {page === 'guide' && <Guide key={part} {...services} part={part} />}
      {modal && (
        <SaveProblem.Provider value={problem}>
          <Suspense fallback={null}>
            {modal.name === 'chat' ? <Chat {...services} /> : <Dialogs {...services} state={modal} />}
          </Suspense>
        </SaveProblem.Provider>
      )}
      {notice && (
        <div
          className={'notice' + (notice.error ? ' error' : '')}
          role={notice.error ? 'alert' : 'status'}
        >
          {!notice.error && <CheckCircle2 />}
          {notice.message}
          <button className="icon" aria-label="Dismiss" onClick={() => setNotice(undefined)}>
            <X />
          </button>
        </div>
      )}
    </>
  )
}
