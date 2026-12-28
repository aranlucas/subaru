import { useEffect, useState, type CSSProperties, type ReactNode } from 'react'
import { ArrowLeft, ChevronDown, Columns2, Expand, ExternalLink, Layers2 } from 'lucide-react'
import { gallery, references, type Reference } from '../vehicle/reference'
import './photo-match.css'

type Props = {photo?:Reference, children:ReactNode, close:()=>void}

// The live WebGL canvas stays mounted on both sides of the comparison.
// A fixed-aspect matte keeps the image and camera in pixel registration.
export function PhotoMatch({photo,children,close}:Props){
  const [amount,setAmount]=useState(50)
  const [split,setSplit]=useState(false)
  const [clean,setClean]=useState(false)
  const [error,setError]=useState(false)
  useEffect(()=>{setError(false);if(!photo)setClean(false)},[photo])
  useEffect(()=>{
    if(!photo)return
    const key=(e:KeyboardEvent)=>{
      if(e.code==='Space'&&!(e.target instanceof HTMLButtonElement || e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement)){
        e.preventDefault()
        setClean(c=>!c)
      }
    }
    window.addEventListener('keydown',key)
    return ()=>window.removeEventListener('keydown',key)
  },[photo])
  return <div className={photo?'comparison'+(clean?' clean':''):'camera-area'} style={photo?{'--ratio':photo.width/photo.height} as CSSProperties:undefined}>
    {photo&&!clean&&<div className="compare-bar">
      <button onClick={close}><ArrowLeft/><span>Vehicle</span></button>
      <label>{photo.label}<ChevronDown/>
        <select value={photo.id} onChange={e=>{location.hash='vehicle/compare/'+e.target.value}} aria-label="Photo angle">
          {references.map(r=><option key={r.id} value={r.id}>{r.label}</option>)}
        </select>
      </label>
      <div><a href={gallery} target="_blank" rel="noreferrer">Cars.com <ExternalLink/></a>
      <button onClick={()=>{setClean(true);document.body.focus()}} aria-label="Hide controls" title="Hide controls · tap image to restore"><Expand/></button></div>
    </div>}
    <div className={photo?'photo-space':'camera-field'} onClick={clean?()=>setClean(false):undefined}>
      <div className={photo?'registered':'camera-frame'}>
        {children}
        {photo&&!error&&<img key={photo.id} className="source-photo" alt={'Cars.com 2020 Forester, '+photo.label}
          referrerPolicy="no-referrer" draggable={false} src={photo.source} onError={()=>setError(true)}
          style={split?{clipPath:'inset(0 0 0 '+(100-amount)+'%)'}:{opacity:amount/100}}/>}
        {photo&&split&&amount>0&&amount<100&&!error&&<i className="compare-line" style={{left:100-amount+'%'}}/>}
      </div>
    </div>
    {photo&&!clean&&<div className="compare-tools">
      {error?<a href={gallery} target="_blank" rel="noreferrer">Photo unavailable · Open Cars.com <ExternalLink/></a>:<>
      <div className="compare-mode">
        <button onClick={()=>setSplit(false)} aria-pressed={!split}><Layers2/>Overlay</button>
        <button onClick={()=>setSplit(true)} aria-pressed={split}><Columns2/>Split</button>
      </div>
      <div className="photo-slider">
        <button onClick={()=>setAmount(0)}>Model</button>
        <input type="range" min="0" max="100" step="1" aria-label="Photo visibility" aria-valuetext={amount+'% photo'} value={amount} onChange={e=>setAmount(e.currentTarget.valueAsNumber)} />
        <button onClick={()=>setAmount(100)}>Photo</button>
        <button className="compare-value" onClick={()=>setAmount(50)} title="Reset to 50%">{amount}%</button>
      </div></>}
    </div>}
  </div>
}
