import { useEffect, useState, useRef, useCallback } from 'react'
import { useAgent } from 'agents/react'
import { useAgentChat } from '@cloudflare/ai-chat/react'
import {
  ArrowUp,
  ArrowUpRight,
  BookOpen,
  Check,
  ChevronRight,
  Database,
  FileText,
  LoaderCircle,
  MessageCircleQuestion,
  RotateCcw,
  Square,
} from 'lucide-react'
import { Modal, type Context } from './common'
import { api } from '../data/store'
import { containsIdentifier } from '../data/publicBook'
import { mileage, shortDate } from '../data/maintenance'
import { parts } from '../data/catalog'
import { searchHistory, questions, type Findings } from '../data/historySearch'
import './chat.css'

type Session = { room: string; inference: boolean }
type Turn = { id: string; role: string; text: string; findings?: Findings }
type ConversationProps = Context & {
  turns: Turn[]
  isBusy?: boolean
  waiting?: boolean
  error?: string
  send: (text: string) => void
  cancel?: () => void
  reset: () => void
  status: string
}

export default function Chat(props: Context) {
  const [session, set] = useState<Session | null>(null)
  const [offline, fallback] = useState(props.actions.backend === 'browser')
  useEffect(() => {
    let active = true
    if (!offline)
      api<Session>('session')
        .then((s) => {
          if (active) set(s)
        })
        .catch(() => {
          if (active) fallback(true)
        })
    return () => {
      active = false
    }
  }, [offline])
  return (
    <Modal title="Ask Roadbook" close={props.actions.close}>
      {offline ? (
        <LocalChat {...props} />
      ) : session ? (
        <CloudChat {...props} session={session} />
      ) : (
        <div className="connecting">
          <LoaderCircle />
          Opening service history…
        </div>
      )}
    </Modal>
  )
}

function LocalChat(props: Context) {
  const [turns, setTurns] = useState<Turn[]>([])
  function search(text: string) {
    const findings = searchHistory(props.book, text)
    setTurns((old) => [
      ...old,
      { id: crypto.randomUUID(), role: 'user', text },
      { id: crypto.randomUUID(), role: 'assistant', text: findings.answer, findings },
    ])
  }
  return (
    <Conversation
      {...props}
      turns={turns}
      send={search}
      reset={() => setTurns([])}
      status="Local record search"
    />
  )
}

function CloudChat({ session, ...props }: Context & { session: Session }) {
  const [connection, setConnection] = useState<'opening' | 'connected' | 'offline'>('opening')
  const agent = useAgent({
    agent: 'RoadbookChat',
    name: session.room,
    onOpen: useCallback(() => setConnection('connected'), []),
    onClose: useCallback(() => setConnection('offline'), []),
    onError: useCallback(() => setConnection('offline'), []),
  })
  const { messages, sendMessage, clearHistory, stop, isStreaming, status, error, isRecovering } =
    useAgentChat({ agent, experimental_throttle: 32 })
  const turns: Turn[] = messages.map((m) => {
    const found = m.parts.find((p) => p.type === 'tool-lookupServiceHistory' && 'output' in p)
    return {
      id: m.id,
      role: m.role,
      text: m.parts.flatMap((p) => (p.type === 'text' ? [p.text] : [])).join(''),
      findings: found && 'output' in found ? (found.output as Findings) : undefined,
    }
  })
  const active = isStreaming || isRecovering || status === 'submitted' || status === 'streaming'
  const info =
    connection === 'connected'
      ? session.inference
        ? 'Workers AI · Service history'
        : 'SQLite · Record search'
      : connection === 'offline'
        ? 'Reconnecting…'
        : 'Connecting…'
  const [local, setLocal] = useState(false)
  if (local) return <LocalChat {...props} />
  return (
    <>
      <Conversation
        {...props}
        turns={turns}
        isBusy={active}
        status={info}
        waiting={connection !== 'connected'}
        error={error ? 'The answer was interrupted. You can retry your question.' : undefined}
        send={(text) => void sendMessage({ text })}
        reset={clearHistory}
        cancel={() => void stop()}
      />
      {connection === 'offline' && (
        <button className="offline-chat" onClick={() => setLocal(true)}>
          Search the loaded records instead
        </button>
      )}
    </>
  )
}

function AnswerSources({ book, actions, result }: Context & { result: Findings }) {
  const [more, show] = useState(false)
  const sources = result.records.filter((r) => book.entries.some((e) => e.id === r.id))
  const part = result.parts[0]
  if (!sources.length && !part) return null
  return (
    <div className="evidence">
      <div className="evidence-title">
        <Check />
        {result.mode === 'ai' ? 'Service records used' : result.source + ' lookup'}
      </div>
      {(more ? sources : sources.slice(0, 2)).map((row) => (
        <button
          className="visit-link"
          key={row.id}
          onClick={() =>
            actions.dialog({ name: 'entry', entry: book.entries.find((e) => e.id === row.id) })
          }
        >
          <FileText />
          <span>
            <b>{shortDate(row.date)}</b> {row.mileage !== null && ' · ' + mileage(row.mileage)}
            <small>
              {row.shop || 'Owner entry'} · {row.title}
            </small>
          </span>
          <ChevronRight />
        </button>
      ))}
      <div className="source-actions">
        {sources.length > 2 && (
          <button className="link" onClick={() => show(!more)}>
            {more ? 'Show fewer' : 'Show ' + sources.length + ' visits'}
          </button>
        )}
        {part && parts[part] && (
          <button className="link" onClick={() => actions.goto('guide', part)}>
            <BookOpen />
            {parts[part].name}
          </button>
        )}
        {result.matches > sources.length && (
          <button className="link" onClick={() => actions.goto('log', part)}>
            View log
            <ArrowUpRight />
          </button>
        )}
      </div>
    </div>
  )
}

function Conversation({
  turns,
  status,
  send,
  reset,
  cancel,
  waiting,
  isBusy,
  error,
  book,
  actions,
}: ConversationProps) {
  const [value, set] = useState('')
  const [clear, confirm] = useState(false)
  const bottom = useRef<HTMLDivElement>(null)
  const field = useRef<HTMLInputElement>(null)
  const privateText = containsIdentifier(value)
  useEffect(() => {
    bottom.current?.scrollIntoView({ block: 'nearest' })
  }, [turns.length, turns.at(-1)?.text, isBusy])
  useEffect(() => {
    if (matchMedia('(min-width: 720px)').matches) field.current?.focus()
  }, [])
  const submit = (raw: string) => {
    const text = raw.trim()
    if (!text || isBusy || waiting || containsIdentifier(text)) return
    send(text)
    set('')
    confirm(false)
    field.current?.focus()
  }
  return (
    <section className="chat">
      <div className="chat-info">
        <span>
          <Database />
          {status}
        </span>
        {turns.length > 0 &&
          (clear ? (
            <span>
              <button
                onClick={() => {
                  reset()
                  confirm(false)
                }}
              >
                Clear chat
              </button>
              <button onClick={() => confirm(false)}>Cancel</button>
            </span>
          ) : (
            <button disabled={isBusy} onClick={() => confirm(true)}>
              <RotateCcw />
              Clear
            </button>
          ))}
      </div>
      <div className="chat-body" role="log" aria-live="polite">
        {!turns.length && !isBusy && (
          <div className="chat-start">
            <MessageCircleQuestion />
            <h3>What’s been done?</h3>
            <p>
              Check {book.entries.length} records for this 2020 Forester. Open a visit to verify dates,
              mileage and work.
            </p>
            <div className="suggestions">
              {questions.map((q) => (
                <button key={q} onClick={() => submit(q)} disabled={waiting}>
                  {q}
                  <ArrowUpRight />
                </button>
              ))}
            </div>
          </div>
        )}
        {turns.map((turn, i) =>
          turn.text || turn.findings ? (
            <div key={turn.id} className={'turn ' + turn.role}>
              {turn.text ? (
                <p className={isBusy && i === turns.length - 1 ? 'writing' : ''}>{turn.text}</p>
              ) : (
                <p className="lookup-preview">{turn.findings?.answer}</p>
              )}
              {turn.findings && <AnswerSources result={turn.findings} book={book} actions={actions} />}
              {turn.role === 'user' && i === turns.length - 1 && !isBusy && (
                <button className="link retry" onClick={() => submit(turn.text)}>
                  Try again
                </button>
              )}
            </div>
          ) : null,
        )}
        {isBusy && (!turns.at(-1)?.text || turns.at(-1)?.role === 'user') && (
          <div className="pending">
            <LoaderCircle />
            {turns.at(-1)?.findings ? 'Writing answer…' : 'Checking service records…'}
          </div>
        )}
        {error && <p className="error-copy">{error}</p>}
        <div ref={bottom} />
      </div>
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault()
          submit(value)
        }}
      >
        <div className="prompt-box">
          <input
            ref={field}
            aria-label="Service question"
            maxLength={500}
            autoComplete="off"
            value={value}
            placeholder="Ask about a part or service…"
            onChange={(e) => set(e.currentTarget.value)}
          />
          {isBusy ? (
            <button type="button" onClick={cancel} className="primary" aria-label="Stop response">
              <Square />
            </button>
          ) : (
            <button
              type="submit"
              className="primary"
              disabled={waiting || !value.trim() || privateText}
              aria-label="Send question"
            >
              <ArrowUp />
            </button>
          )}
        </div>
        <small className={privateText ? 'error-copy' : ''}>
          {privateText
            ? 'Remove personal or vehicle identifiers before sending.'
            : 'Keep private details out of chat. Verify answers against the linked records.'}
        </small>
      </form>
    </section>
  )
}
