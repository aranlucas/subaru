import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import {
  ArrowLeft,
  ChevronDown,
  Columns2,
  Expand,
  ExternalLink,
  Layers2,
  ScanLine,
  ZoomIn,
  ZoomOut,
} from 'lucide-react'
import { gallery, references, type Reference } from '../vehicle/reference'
import './photo-match.css'

type Props = { photo?: Reference; children: ReactNode; close: () => void }

type Mode = 'align' | 'overlay' | 'split'
const center = { x: 50, y: 50 }

// The red channel carries the model luminance, green and blue carry the
// photograph. Multiplied over white, coincident edges return to neutral.
function RegistrationFilters() {
  return (
    <svg className="match-filters" aria-hidden="true" width="0" height="0">
      <defs>
        <filter id="match-model" colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
          <feColorMatrix values=".2126 .7152 .0722 0 0  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0" />
        </filter>
        <filter id="match-photo" colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
          <feColorMatrix values="0 0 0 0 1  .2126 .7152 .0722 0 0  .2126 .7152 .0722 0 0  0 0 0 1 0" />
        </filter>
      </defs>
    </svg>
  )
}

// The live WebGL canvas stays mounted on both sides of the comparison.
// A fixed-aspect matte keeps the image and camera in pixel registration.
export function PhotoMatch({ photo, children, close }: Props) {
  const [amount, setAmount] = useState(50)
  const [mode, setMode] = useState<Mode>('align')
  const [zoom, setZoom] = useState(false)
  const [point, setPoint] = useState(center)
  const drag = useRef<{ x: number; y: number; start: typeof center } | null>(null)
  const panned = useRef(false)
  const split = mode === 'split'
  const align = mode === 'align' && amount > 0 && amount < 100
  const choose = (next: Mode) => {
    setMode(next)
    if (amount === 0 || amount === 100) setAmount(50)
  }
  const [clean, setClean] = useState(false)
  const [error, setError] = useState(false)
  useEffect(() => {
    setError(false)
    setPoint(center)
    setZoom(false)
    if (!photo) setClean(false)
  }, [photo])
  useEffect(() => {
    if (!photo) return
    const key = (e: KeyboardEvent) => {
      if (
        e.code === 'Space' &&
        !(
          e.target instanceof HTMLButtonElement ||
          e.target instanceof HTMLInputElement ||
          e.target instanceof HTMLSelectElement
        )
      ) {
        e.preventDefault()
        setClean((c) => !c)
      }
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [photo])
  return (
    <div
      className={photo ? 'comparison' + (clean ? ' clean' : '') : 'camera-area'}
      style={photo ? ({ '--ratio': photo.width / photo.height } as CSSProperties) : undefined}
    >
      {photo && !clean && (
        <div className="compare-bar">
          <button onClick={close}>
            <ArrowLeft />
            <span>Vehicle</span>
          </button>
          <label>
            {photo.label}
            <ChevronDown />
            <select
              value={photo.id}
              onChange={(e) => {
                location.hash = 'vehicle/compare/' + e.target.value
              }}
              aria-label="Photo angle"
            >
              {references.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.label}
                </option>
              ))}
            </select>
          </label>
          <div>
            <a href={gallery} target="_blank" rel="noreferrer">
              Cars.com <ExternalLink />
            </a>
            <button
              onClick={() => {
                setPoint(center)
                setZoom((v) => !v)
              }}
              aria-label={zoom ? 'Fit vehicle' : 'Zoom in'}
              title={zoom ? 'Fit vehicle' : 'Zoom in · drag to pan'}
            >
              {zoom ? <ZoomOut /> : <ZoomIn />}
            </button>
            <button
              onClick={() => {
                setClean(true)
                document.body.focus()
              }}
              aria-label="Hide controls"
              title="Hide controls · tap image to restore"
            >
              <Expand />
            </button>
          </div>
        </div>
      )}
      <div
        className={photo ? 'photo-space' : 'camera-field'}
        onPointerDownCapture={photo ? () => { panned.current = false } : undefined}
        onClick={clean ? () => { if (!panned.current) setClean(false) } : undefined}
      >
        <div
          className={
            photo
              ? 'registered' + (align && !error ? ' align' : '') + (zoom ? ' magnified' : '')
              : 'camera-frame'
          }
          style={
            photo
              ? ({
                  '--model-alpha': Math.min(1, (100 - amount) / 50),
                  '--zoom-origin': point.x + '% ' + point.y + '%',
                } as CSSProperties)
              : undefined
          }
          onDoubleClick={
            photo
              ? (e) => {
                  const box = e.currentTarget.getBoundingClientRect()
                  setPoint({
                    x: (100 * (e.clientX - box.left)) / box.width,
                    y: (100 * (e.clientY - box.top)) / box.height,
                  })
                  setZoom((v) => !v)
                }
              : undefined
          }
          onPointerDown={
            photo && zoom
              ? (e) => {
                  e.currentTarget.setPointerCapture(e.pointerId)
                  drag.current = { x: e.clientX, y: e.clientY, start: point }
                }
              : undefined
          }
          onPointerMove={
            photo && zoom
              ? (e) => {
                  const d = drag.current
                  if (!d || !e.currentTarget.hasPointerCapture(e.pointerId)) return
                  const { width, height } = e.currentTarget.getBoundingClientRect()
                  if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 3) panned.current = true
                  const limit = (v: number) => Math.min(100, Math.max(0, v))
                  setPoint({
                    x: limit(d.start.x + ((d.x - e.clientX) * 100) / width),
                    y: limit(d.start.y + ((d.y - e.clientY) * 100) / height),
                  })
                }
              : undefined
          }
          onLostPointerCapture={() => {
            drag.current = null
          }}
        >
          {children}
          {photo && !error && (
            <img
              key={photo.id}
              className="source-photo"
              alt={'Cars.com 2020 Forester, ' + photo.label}
              referrerPolicy="no-referrer"
              draggable={false}
              src={photo.source}
              onError={() => setError(true)}
              style={
                split
                  ? {
                      clipPath:
                        'inset(0 0 0 ' + (zoom ? (100 - amount + point.x) / 2 : 100 - amount) + '%)',
                    }
                  : { opacity: align ? Math.min(1, amount / 50) : amount / 100 }
              }
            />
          )}
          {photo && <RegistrationFilters />}
          {photo && split && amount > 0 && amount < 100 && !error && (
            <i className="compare-line" style={{ left: 100 - amount + '%' }} />
          )}
        </div>
      </div>
      {photo && !clean && (
        <div className="compare-tools">
          {error ? (
            <a href={gallery} target="_blank" rel="noreferrer">
              Photo unavailable · Open Cars.com <ExternalLink />
            </a>
          ) : (
            <>
              <div className="compare-mode">
                <button
                  onClick={() => choose('align')}
                  aria-pressed={mode === 'align'}
                  title="Cyan model · Red photo"
                >
                  <ScanLine />
                  Align
                </button>
                <button onClick={() => choose('overlay')} aria-pressed={mode === 'overlay'}>
                  <Layers2 />
                  Overlay
                </button>
                <button onClick={() => choose('split')} aria-pressed={split}>
                  <Columns2 />
                  Split
                </button>
              </div>
              <div className={'photo-slider' + (mode === 'align' ? ' color-key' : '')}>
                <button onClick={() => setAmount(0)}>Model</button>
                <input
                  type="range"
                  min="0"
                  max="100"
                  step="1"
                  aria-label="Photo visibility"
                  aria-valuetext={amount + '% photo'}
                  value={amount}
                  onChange={(e) => setAmount(e.currentTarget.valueAsNumber)}
                />
                <button onClick={() => setAmount(100)}>Photo</button>
                <button className="compare-value" onClick={() => setAmount(50)} title="Reset to 50%">
                  {amount}%
                </button>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}
