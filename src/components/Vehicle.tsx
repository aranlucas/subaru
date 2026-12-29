import {useEffect,useLayoutEffect,useRef,useState,type Dispatch,type SetStateAction} from 'react'
import {
  ArrowLeft,BookOpen,CarFront,Check,ChevronDown,ChevronRight,DoorOpen,
  Images,Eye,EyeOff,Focus,Gauge,History,Layers3,Lightbulb,LoaderCircle,Maximize2,Minimize2,Minus,Mouse,Pencil,Plus,RefreshCw,RotateCcw,SearchX,X,
} from 'lucide-react'
import { partInfo,partsOf,systems,systemIds,findParts,parts,partIds,type PartId } from '../data/catalog'
import { forecast,currentMileage,shortDate,mileage,ruleText,workFor,workLabel,type Entry } from '../data/maintenance'
import { comparisonPose,initialPose,motionIds,movingParts,toggleMotion,type Motion,type Pose } from '../vehicle/mechanics'
import { fasciaPieces,pieceLabel } from '../vehicle/callouts'
import { PhotoMatch } from './PhotoMatch'
import type { Reference } from '../vehicle/reference'
import { factoryFinish } from '../data/finish'
import type { Viewer } from '../vehicle/scene'
import { SearchBox,type Context } from './common'

type Props=Context & {photo?:Reference,part:PartId|null, active:boolean}
type Change=Dispatch<SetStateAction<Pose>>

const pinNames:Partial<Record<PartId,string>>={
  oil:'Engine',headlights:'Headlights',tires:'Wheels & tires',cvt:'Drivetrain',frontPads:'Front brakes',tailLights:'Tail lights'
}
const motionSets:Motion[][]=[
  ['hood','hatch','fuel','airbox','fuseLid','cargoFloor'],['frontL','frontR','rearL','rearR'],
  ['windowFL','windowFR','windowRL','windowRR'],['glovebox','console','seatL','seatR']
]

function PanelControls({pose,update,focus,reset,lights,toggleLights}:{pose:Pose,update:Change,focus:(id:Motion)=>void,reset:()=>void,lights:boolean,toggleLights:()=>void}){
  const [show,setShow]=useState(false)
  const ref=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    if(!show)return
    const close=(e:Event)=>{if(!ref.current?.contains(e.target as Node))setShow(false)}
    const escape=(e:KeyboardEvent)=>{if(e.key==='Escape'){e.stopPropagation();setShow(false)}}
    document.addEventListener('pointerdown',close)
    document.addEventListener('keydown',escape,true)
    return ()=>{document.removeEventListener('pointerdown',close);document.removeEventListener('keydown',escape,true)}
  },[show])
  const change=(id:Motion)=>update(p=>({...p,open:toggleMotion(p.open,id)}))
  return <div className="panel-controls" ref={ref}>
    <button className="glass panel-trigger" aria-label="Open panel controls" aria-expanded={show} onClick={()=>setShow(s=>!s)}>
      <DoorOpen/><span>Panels{pose.open.length?' · '+pose.open.length:''}</span><ChevronDown/>
    </button>
    {show&&<div className="panel-pop">
      <div className="pop-title"><strong>Open panels</strong><button className="icon" onClick={()=>setShow(false)} aria-label="Close panel controls"><X/></button></div>
      <div className="pop-actions">
        <button onClick={()=>update(p=>({...p,open:motionIds}))}>Open all</button>
        <button onClick={()=>{update(p=>({...p,open:[]}));reset()}}>Close all</button>
      </div>
      {motionSets.map(set=><div className="panel-set" key={set[0]}>
        {set.map(id=><div className="panel-row" key={id}>
          <button aria-pressed={pose.open.includes(id)} onClick={()=>change(id)}>
            <span className="check">{pose.open.includes(id)&&<Check/>}</span>{movingParts[id]}</button>
          <button className="inspect" aria-label={'Inspect '+movingParts[id]} title={'Inspect '+movingParts[id]} onClick={()=>{
            if(!pose.open.includes(id))change(id)
            setShow(false);focus(id)
          }}><Focus/></button>
        </div>)}
      </div>)}
      <div className="panel-options">
        <button onClick={toggleLights} aria-pressed={lights}><Lightbulb/> Lights</button>
        <button onClick={()=>update(p=>({...p,pins:!p.pins}))} aria-pressed={pose.pins}>{pose.pins?<Eye/>:<EyeOff/>} Pins</button>
        <button onClick={()=>{reset();setShow(false)}}><RotateCcw/> View</button>
      </div>
    </div>}
  </div>
}

function Explorer({part,book,actions,piece,inspect}:Props & {piece?:string,inspect:(name?:string)=>void}){
  const [query,setQuery]=useState('')
  const rail=useRef<HTMLElement>(null)
  const selected=part&&partInfo(part)
  const due=part&&forecast(part,book)
  const idList=selected?partsOf(selected.system):findParts(query)
  useLayoutEffect(()=>{if(rail.current)rail.current.scrollTop=0},[part])
  const select=(id:PartId)=>{
    actions.goto('vehicle',id)
    if(matchMedia('(max-width: 820px)').matches)window.scrollTo({top:0,behavior:'smooth'})
  }
  const entry=(record:Entry)=>actions.dialog({name:'entry',entry:record})
  if(part&&selected&&due){
    const inspection=part==='brakeCheck'
    const on=inspection?due.last:due.lastChange
    const last=due.last
    return <aside className="explorer detail" ref={rail} aria-label="Parts explorer">
      <button className="back" onClick={()=>actions.goto('vehicle')}><ArrowLeft/>Parts explorer</button>
      <h2>{systems[selected.system]}</h2>
      <div className="part-list">
        {idList.map(id=>{
          const event=forecast(id,book).last
          return <button key={id} aria-pressed={part===id} onClick={()=>select(id)}><span>{parts[id].name}</span>
            {event&&<small>{shortDate(event.date)}</small>}<ChevronRight/></button>
        })}
      </div>
      <section className="part-data" key={part}>
        <h3>{selected.name}</h3>
        {fasciaPieces[part]&&<div className="piece-list" aria-label="Bumper components">
          {fasciaPieces[part].map(([id,label])=><button key={id} aria-pressed={piece===id} onClick={()=>inspect(piece===id?undefined:id)}>{label}</button>)}
        </div>}
        <div className="key-value"><span>{inspection?'Last brake service':'Last changed'}</span>{on?<button onClick={()=>entry(on)}>{shortDate(on.date)} <Pencil/></button>:<button onClick={()=>actions.dialog({name:'entry',part,action:inspection?'Inspected':'Replaced'})}>Add date <Plus/></button>}</div>
        {on&&<p className="small right">{[inspection?workLabel(on,part):'',on.mileage!==null?mileage(on.mileage):'Mileage unknown',on.shop].filter(Boolean).join(' · ')}</p>}
        {last&&last!==on&&<div className="key-value"><span>Last {workFor(last,part)?.action.toLowerCase()}</span><button onClick={()=>entry(last)}>{shortDate(last.date)} <Pencil/></button></div>}
        <div className="rule">{ruleText(due.rule,!on&&!last)}</div>
        {due.rule&&<p className="next"><i className={due.label==='Due'?'orange':''}/>{['Check history','Recorded'].includes(due.label)?due.summary:(due.label==='Due'?'Review · ':'Next · ')+due.summary}</p>}
        <p className="small">{selected.shop}</p>
        <div className="detail-actions"><button className="primary" onClick={()=>actions.dialog({name:'entry',part})}><Plus/>Log service</button>
          <button className="secondary" aria-label="View part service history" title="Part history" onClick={()=>actions.goto('log',part)}><History/></button></div>
        <button className="guide-link" onClick={()=>actions.goto('guide',part)}><BookOpen/>Maintenance guide<ChevronRight/></button>
      </section>
    </aside>
  }
  return <aside className="explorer" aria-label="Parts explorer" ref={rail}>
    <h2>Parts explorer</h2>
    <SearchBox value={query} onChange={setQuery} shortcut/>
    {query.trim()?<div className="search-list">
      {idList.map(id=><button className="system" key={id} onClick={()=>select(id)}>
        <img alt="" src={'/parts/'+parts[id].system+'.webp'}/><span>{parts[id].name}<small>{systems[parts[id].system]}</small></span><ChevronRight/>
      </button>)}
      {!idList.length&&<div className="empty"><SearchX/><h3>No parts found</h3><button onClick={()=>setQuery('')}>Clear search</button></div>}
    </div>:<div className="system-list">
      {systemIds.map(system=><button key={system} className="system" onClick={()=>select(partsOf(system)[0])}>
        <img alt="" src={'/parts/'+system+'.webp'}/><span>{systems[system]}<small>{partsOf(system).length} parts</small></span><ChevronRight/>
      </button>)}
    </div>}
  </aside>
}

export default function Vehicle(props:Props){
  const {book,actions,part,active,photo}=props
  const canvas=useRef<HTMLCanvasElement>(null)
  const scene=useRef<Viewer|null>(null)
  const callouts=useRef<HTMLDivElement>(null)
  const [piece,setPiece]=useState<string>()
  const [pose,setPose]=useState<Pose>(()=>({...initialPose,part,exploded:!!part}))
  const [full,setFull]=useState(false)
  const [status,setStatus]=useState<'loading'|'ready'|'error'|'reload'>('loading')
  const [attempt,setAttempt]=useState(0)
  const [light,setLight]=useState<boolean>()
  const pins=useRef(new Map<PartId,HTMLButtonElement>())
  const returnPose=useRef<Pose>(initialPose)
  const openFocus=useRef<Motion|undefined>(undefined)
  const ui=useRef({actions,pose,settings:book.settings})
  const miles=currentMileage(book)
  const focus=part?partInfo(part):null
  const reset=()=>scene.current?.reset()
  const change=(id:Motion)=>{
    if(ui.current.pose.part)ui.current.actions.goto('vehicle')
    setPose(p=>({...p,part:null,exploded:false,open:toggleMotion(p.open,id)}))
  }
  useLayoutEffect(()=>{
    ui.current={actions,pose:photo?comparisonPose(photo):pose,settings:photo?{...book.settings,...factoryFinish}:book.settings}
    if(part!==pose.part){
      if(!pose.part&&part)returnPose.current=pose
      setPose(p=>part?{...p,part,exploded:true,amount:1,open:[]}:
        {...returnPose.current,pins:p.pins})
    }
  },[pose,part,book.settings,actions,photo])
  useEffect(()=>{
    let stopped=false
    let retry:number|undefined
    async function load(retried=false){
      // A new deployment can invalidate a lazy chunk before the page
      // finishes loading. Retry the import once without losing local edits.
      const module=await import('../vehicle/scene').catch(error=>{
        if(stopped)return
        if(!retried)retry=window.setTimeout(()=>void load(true),1500)
        else{console.error(error);setStatus('reload')}
      })
      if(!module||stopped||!canvas.current)return
      try{
        const {createViewer}=module
        scene.current=createViewer(canvas.current,ui.current.pose,ui.current.settings,{
          callouts:callouts.current!,
          inspect:setPiece,
          ready:()=>setStatus('ready'),
          failed:reload=>setStatus(reload?'reload':'error'),
          select:id=>{setFull(false);ui.current.actions.goto('vehicle',id)},
          open:change,
          pin(id,x,y){
            const el=pins.current.get(id)
            if(!el)return
            el.hidden=x===undefined
            if(x!==undefined)el.style.transform='translate3d('+x+'px,'+y+'px,0) translate(-50%,-50%)'
          },
        })
      }catch(error){console.error(error);setStatus('error')}
    }
    void load()
    return ()=>{stopped=true;window.clearTimeout(retry);scene.current?.dispose();scene.current=null}
  },[attempt])
  useEffect(()=>{
    scene.current?.configure(ui.current.pose,photo||light===undefined?ui.current.settings:{...book.settings,lamps:light})
    if(openFocus.current){scene.current?.focus(openFocus.current);openFocus.current=undefined}
  },[pose,book.settings,light,status,photo])
  useEffect(()=>{setLight(undefined)},[book.settings.lamps])
  useEffect(()=>{
    if(!active){setFull(false);return}
    const escape=(e:KeyboardEvent)=>{
      if(e.key!=='Escape'||document.querySelector('dialog[open]'))return
      if(photo)ui.current.actions.goto('vehicle')
      else if(piece)scene.current?.piece()
      else if(full)setFull(false)
      else if(part)ui.current.actions.goto('vehicle')
      else{setPose(p=>({...initialPose,pins:p.pins}));reset()}
    }
    window.addEventListener('keydown',escape)
    return ()=>window.removeEventListener('keydown',escape)
  },[active,full,part,piece,photo])
  const mode=(exploded:boolean)=>{
    setPose(p=>({...p,exploded,amount:1,open:[]}))
    if(exploded===pose.exploded)reset()
  }
  const hint=pose.open.length===1?movingParts[pose.open[0]]+' open':pose.open.length+' panels open'
  return <main className={'vehicle'+(full?' expanded':'')+(photo?' comparing':'')} hidden={!active}>
    <section className={'stage'+(part?' isolated':'')+(pose.exploded?' spread':'')} aria-label="Interactive vehicle model">
      <div className="landscape"/>
      <div className="workbench"/>
      {status!=='ready'&&<img className="poster" alt="" src={'/model/forester.webp?v='+import.meta.env.VITE_FORESTER_ASSET}/>}
      <PhotoMatch photo={photo} close={()=>actions.goto('vehicle')}>
      <canvas ref={canvas} key={attempt} className={status==='ready'?'live':''} tabIndex={0}
        aria-disabled={!!photo}
        aria-label="3D Forester. Drag or use arrow keys to rotate, scroll or press plus and minus to zoom. Select a panel to open it."
        onKeyDown={e=>{
          if(photo)return
          if(e.key==='+'||e.key==='=')scene.current?.zoom(.83)
          else if(e.key==='-')scene.current?.zoom(1.2)
          else if(e.key==='Home')reset()
          else if(e.key.startsWith('Arrow'))scene.current?.orbit(e.key==='ArrowLeft'?.21:e.key==='ArrowRight'?-.21:0,e.key==='ArrowUp'?-.12:e.key==='ArrowDown'?.12:0)
          else return
          e.preventDefault()
        }}/>
      </PhotoMatch>
      <div className="callouts" ref={callouts} hidden/>
      <div className="stage-heading" key={part??'car'} hidden={!part&&pose.open.length>0}>
        {focus?<><button className="back" onClick={()=>piece?scene.current?.piece():actions.goto('vehicle')}><ArrowLeft/>{piece?focus.name:'2020 Subaru Forester'}</button>
        <h1>{piece?pieceLabel(part!,piece):focus.name}</h1></>:<>
          <h1>2020 Subaru Forester</h1>
          <div className="spec"><span>2.5L BOXER</span><i/><span>AWD</span><b/>
            <button title={book.settings.mileage===null?'Last recorded odometer · Edit mileage':'Update mileage'} onClick={()=>actions.dialog({name:'settings'})}>
              <Gauge/>{miles!==null?mileage(miles):'Set mileage'}<Pencil/>
            </button>
          </div></>}
      </div>
      {!part&&!pose.exploded&&status==='ready'&&<PanelControls pose={pose} update={setPose}
        focus={id=>{if(pose.open.includes(id))scene.current?.focus(id);else openFocus.current=id}}
        reset={reset} lights={light??book.settings.lamps} toggleLights={()=>setLight(!(light??book.settings.lamps))}/>}
      {pose.exploded&&!piece&&<div className="panel-controls">
        <button className="glass panel-trigger" aria-label="Show part labels" aria-pressed={pose.pins}
          onClick={()=>setPose(p=>({...p,pins:!p.pins}))}>{pose.pins?<Eye/>:<EyeOff/>}<span>Labels</span></button>
      </div>}
      {partIds.map(id=><button className={'pin'+(part===id?' selected':'')} key={id} hidden ref={el=>{if(el)pins.current.set(id,el);else pins.current.delete(id)}}
        aria-label={'Explore '+(part?parts[id].name:(pinNames[id]??parts[id].name))} data-name={part?parts[id].name:(pinNames[id]??parts[id].name)} onClick={()=>{if(part===id){scene.current?.inspect(id);return}setFull(false);actions.goto('vehicle',id)}}><Plus/></button>)}
      {status==='loading'&&<span className="loading-model" role="status"><LoaderCircle/>Preparing 3D</span>}
      {status==='error'&&<button className="loading-model" onClick={()=>{setStatus('loading');setAttempt(a=>a+1)}}><RefreshCw/>Retry 3D</button>}
      {status==='reload'&&<button className="loading-model" onClick={()=>location.reload()}><RefreshCw/>Reload page to retry 3D</button>}
      <div className="stage-footer">
        {piece?<button className="return-pieces glass" onClick={()=>scene.current?.piece()}><ArrowLeft/>All parts</button>:pose.exploded?<label className="separation">
          <span>Separation</span>
          <input type="range" aria-label="Part separation" min="0" max="140" step="1" value={Math.round(100*pose.amount)}
            aria-valuetext={Math.round(100*pose.amount)+' percent'} onChange={e=>{
              const amount=e.currentTarget.valueAsNumber/100
              setPose(p=>({...p,amount}))
            }}/>
        </label>:<div className="rotate">{pose.open.length?<button onClick={()=>mode(false)} title={hint}><X/>Close all</button>:<><Mouse/><span>Drag to rotate</span></>}</div>}
        <div className="switch glass" aria-label="Model display">
          <button aria-pressed={!pose.exploded} onClick={()=>mode(false)}><CarFront/>Assembled</button>
          <button aria-pressed={pose.exploded} onClick={()=>mode(true)}><Layers3/>Exploded</button>
        </div>
        <div className="cam-controls">
          {!pose.part&&!pose.exploded&&<button className="glass photo-launch" title="Compare to Cars.com" aria-label="Compare with reference photo" onClick={()=>{location.hash='vehicle/compare/front-angle'}}><Images/></button>}
          <button className="glass" aria-label="Zoom out" onClick={()=>scene.current?.zoom(1.22)}><Minus/></button>
          <button className="glass" aria-label="Zoom in" onClick={()=>scene.current?.zoom(.82)}><Plus/></button>
          <button className="glass" aria-label={full?'Exit expanded view':'Expand viewer'} onClick={()=>setFull(s=>!s)}>{full?<Minimize2/>:<Maximize2/>}</button>
        </div>
      </div>
      {(part||pose.exploded||pose.open.length>0)&&<button className="reset glass" aria-label="Reset camera" title="Reset camera" onClick={reset}><RotateCcw/></button>}
    </section>
    <Explorer {...props} piece={piece} inspect={name=>scene.current?.piece(name)}/>
  </main>
}

