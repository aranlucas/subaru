import { createContext, useContext, useEffect, useRef, type ReactNode } from 'react'
import { ExternalLink, Search, X } from 'lucide-react'
import { parts, systems, systemIds, partsOf, type PartId, type Action } from '../data/catalog'
import type { Backend } from '../data/store'
import { currentMileage, mileage, type Book, type Entry, type Due } from '../data/maintenance'

export type Page = 'vehicle' | 'dashboard' | 'plan' | 'log' | 'guide'
export const SaveProblem = createContext('')
export type ModalState =
  | { name: 'chat' }
  | { name: 'access' }
  | { name: 'entry'; entry?: Entry; part?: PartId; action?: Action; registration?: boolean; draft?: Partial<Entry> }
  | { name: 'import' }
  | { name: 'settings'; section?: 'vehicle' | 'model' | 'driving' | 'backup' }
  | { name: 'tracking'; field: 'tires' | 'registration' | 'value' | 'recalls' }
  | { name: 'files' }
export type Actions = {
  goto: (page: Page, part?: PartId) => void
  dialog: (state: ModalState) => void
  close: () => void
  save: (book: Book, message: string) => Promise<boolean>
  busy: boolean
  backend: Backend
  owner: boolean
  authenticate: (file?: File) => Promise<void>
}
export type Context = { book: Book; actions: Actions }

export function SearchBox({
  value,
  onChange,
  label = 'Search parts',
  shortcut = false,
}: {
  value: string
  onChange: (value: string) => void
  label?: string
  shortcut?: boolean
}) {
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (!shortcut) return
    const handle = (e: KeyboardEvent) => {
      if (
        e.key !== '/' ||
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        !input.current?.getClientRects().length ||
        document.querySelector('dialog[open]') ||
        (e.target as Element)?.closest('input,textarea,select')
      )
        return
      e.preventDefault()
      input.current.focus()
    }
    window.addEventListener('keydown', handle)
    return () => window.removeEventListener('keydown', handle)
  }, [shortcut])
  return (
    <div className="search">
      <Search />
      <input
        type="search"
        ref={input}
        aria-label={label}
        placeholder={label}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
      {value ? (
        <button
          aria-label="Clear search"
          onClick={() => {
            onChange('')
            input.current?.focus()
          }}
        >
          <X />
        </button>
      ) : (
        shortcut && <kbd>/</kbd>
      )}
    </div>
  )
}

export function PartOptions({ exclude = [] }: { exclude?: PartId[] }) {
  return systemIds.map((system) => (
    <optgroup key={system} label={systems[system]}>
      {partsOf(system)
        .filter((id) => !exclude.includes(id))
        .map((id) => (
          <option key={id} value={id}>
            {parts[id].name}
          </option>
        ))}
    </optgroup>
  ))
}

export function Modal({
  title,
  close,
  children,
  wide = false,
}: {
  title: string
  close: () => void
  children: ReactNode
  wide?: boolean
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const error = useContext(SaveProblem)
  useEffect(() => {
    const el = ref.current!
    el.showModal()
    const scroll = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      el.close()
      document.body.style.overflow = scroll
    }
  }, [])
  return (
    <dialog
      ref={ref}
      aria-labelledby="modal-heading"
      className={wide ? 'wide' : ''}
      onCancel={(event) => {
        event.preventDefault()
        close()
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          const rect = e.currentTarget.getBoundingClientRect()
          if (
            e.clientX < rect.left ||
            e.clientX > rect.right ||
            e.clientY < rect.top ||
            e.clientY > rect.bottom
          )
            close()
        }
      }}
    >
      <header className="modal-head">
        <h2 id="modal-heading">{title}</h2>
        <button className="icon" type="button" onClick={close} aria-label="Close">
          <X />
        </button>
      </header>
      {error && (
        <p className="save-problem" role="alert">
          {error}
        </p>
      )}
      {children}
    </dialog>
  )
}

export function External({ href, children }: { href: string; children: ReactNode }) {
  return (
    <a className="external" href={href} target="_blank" rel="noopener noreferrer">
      {children}
      <ExternalLink size={15} />
    </a>
  )
}
export function Badge({ due }: { due: Due }) {
  return (
    <span
      className={
        'badge ' +
        (due.label === 'Due'
          ? 'warn'
          : due.label === 'Due soon'
            ? 'soon'
            : due.label === 'Tracked'
              ? 'ok'
              : '')
      }
    >
      {due.label}
    </span>
  )
}

export function PageHeading({
  book,
  title,
  children,
}: {
  book: Book
  title: string
  children?: ReactNode
}) {
  const miles = currentMileage(book)
  return (
    <div className="page-head">
      <div className="page-inner">
        <div>
          <div className="eyebrow">
            2020 Subaru Forester{' '}
            {miles !== null && (
              <>
                <i /> {mileage(miles)}
              </>
            )}
          </div>
          <h1>{title}</h1>
        </div>
        <div className="header-actions">{children}</div>
      </div>
    </div>
  )
}
export const failure = (error: unknown) =>
  error instanceof Error ? error.message : 'Could not complete that action.'
