import {useState} from 'react'
import {CalendarDays,ChevronRight,Download,FileText,Files,History,Plus,Upload} from 'lucide-react'
import {type PartId,partInfo,parts} from '../data/catalog'
import {mileage,sortedEntries,shortDate,recordTitle,dollars,workFor,type Entry} from '../data/maintenance'
import {download} from '../data/store'
import { PageHeading,PartOptions,SearchBox,type Context } from './common'

function csv(entries:Entry[]){
  const field=(s:string|number|null)=>{
    const value=String(s??'')
    return '"'+(/^[=+@\-\t\r]/.test(value)?"'":'')+value.replaceAll('"','""')+'"'
  }
  const lines=[['Date','Odometer (mi)','Record','Shop','Work','Cost (USD)','Details','Source page'],
    ...entries.map(e=>[e.date,e.mileage,e.kind??'service',e.shop,e.work.map(w=>parts[w.part].name+' · '+w.action).join(', '),e.cost,e.notes,e.page??''])]
  const content=lines.map(row=>row.map(field).join(',')).join('\r\n')
  download(new Blob(['\ufeff'+content],{type:'text/csv;charset=utf-8'}),'Forester-service-log.csv')
}
export default function ServiceLog({book,actions,part}:Context&{part:PartId|null}){
  const [query,setQuery]=useState('')
  const [kind,setKind]=useState<'all'|'service'|'registration'>('all')
  const [only,setOnly]=useState<PartId|''>(part??'')
  const visible=sortedEntries(book.entries).filter(e=>{
    if(kind!=='all'&&(e.kind??'service')!==kind||only&&!workFor(e,only))return false
    const terms=[e.date,shortDate(e.date),e.mileage,mileage(e.mileage),e.notes,e.shop,recordTitle(e),...e.work.map(w=>parts[w.part].name+' '+w.action)].join(' ').toLowerCase()
    return query.trim().toLowerCase().split(/\s+/).every(word=>terms.includes(word))
  })
  const edit=(entry:Entry)=>actions.dialog({name:'entry',entry})
  const hasFiles=book.reports.length>0
  const hasFilters=!!query||!!only||kind!=='all'
  const count=book.entries.filter(e=>e.kind!=='registration').length
  return <main className="page">
    <PageHeading title="Service log" book={book}>
      <button className="secondary" onClick={()=>actions.dialog({name:'files'})}><Files/>Reports {hasFiles&&('('+book.reports.length+')')}</button>
      <button className="secondary" onClick={()=>actions.dialog({name:'import'})}><Upload/>Import CARFAX</button>
    </PageHeading>
    <div className="page-content">
      <div className="toolbar">
        <SearchBox value={query} onChange={setQuery} label="Search service history" shortcut/>
        <select value={kind} aria-label="Record type" onChange={e=>setKind(e.target.value as typeof kind)}><option value="all">All records</option><option value="service">Service only</option><option value="registration">Registration & title</option></select>
        <select value={only} aria-label="Filter by part" onChange={e=>setOnly(e.target.value as PartId| '')}><option value="">All parts</option><PartOptions/></select>
        <button className="secondary export" title="Download filtered records as CSV" onClick={()=>csv(visible)} disabled={!visible.length}><Download/>Export CSV</button>
      </div>
      <div className="countline"><span>{hasFilters?visible.length+' matching records':count+' service visits · '+(book.entries.length-count)+' registration or title entries'}</span>
        {only&&<button className="link" onClick={()=>actions.goto('vehicle',only)}>View {partInfo(only).name.toLowerCase()} in 3D <ChevronRight/></button>}
        {!only&&<span className="faint">Newest first</span>}
      </div>
      <section className="card table log-table" aria-label="Service history">
        <div className="table-head log-row"><span>Date</span><span>Service</span><span>Odometer</span><span>Shop</span><span>Cost</span><span/></div>
        {visible.map(e=>{
          const first=e.work[0]?.part,system=first?parts[first].system:null
          return <button className="log-row table-row" key={e.id} onClick={()=>edit(e)}>
            <time dateTime={e.date}>{shortDate(e.date)}</time>
            <span className="log-main">{system?<img src={'/parts/'+system+'.webp'} alt=""/>:<span className="log-fallback">{e.kind==='registration'?<FileText/>:<CalendarDays/>}</span>}
              <span><strong>{recordTitle(e)}</strong><small>{e.reportId==='car-care'?'CARFAX Car Care':e.reportId?'Report':'Manual record'}{e.page&&' · p. '+e.page}</small></span>
            </span>
            <span className="odometer">{e.mileage!==null?mileage(e.mileage):'—'}</span><span className="shop">{e.shop||'—'}</span>
            <span className="cost">{e.cost===null?'—':dollars(e.cost)}</span><ChevronRight/>
          </button>
        })}
        {!visible.length&&<div className="empty"><History/><h3>{hasFilters?'No matching records':'Start your service log'}</h3>{hasFilters?
          <button className="link" onClick={()=>{setKind('all');setOnly('');setQuery('')}}>Clear filters</button>:
          <button className="primary" onClick={()=>actions.dialog({name:'entry'})}><Plus/>Log service</button>}</div>}
      </section>
      <p className="footnote">Select a visit to read the original service description or update the work, mileage and cost. Missing costs are left blank.</p>
    </div>
  </main>
}
