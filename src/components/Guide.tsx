import {Fragment,useState} from 'react'
import {BookOpen,Box,ChevronDown,History,Plus,SearchX,SlidersHorizontal} from 'lucide-react'
import {booklet,manual,partInfo,parts,systems,systemIds,findParts,type PartId} from '../data/catalog'
import {forecast,ruleText,shortDate,mileage,workFor,currentMileage,number} from '../data/maintenance'
import {Badge,External,PageHeading,SearchBox,type Context} from './common'

export default function Guide({book,actions,part}:Context&{part:PartId|null}){
  const [query,setQuery]=useState('')
  const [filter,setFilter]=useState('')
  const [system,setSystem]=useState('')
  const [expanded,setExpanded]=useState<PartId|null>(part)
  const items=findParts(query).filter(id=>!system||parts[id].system===system)
    .map(id=>({id,due:forecast(id,book),item:partInfo(id)})).filter(row=>!filter||filter===row.due.label)
  if(part)items.sort((a,b)=>Number(b.id===part)-Number(a.id===part))
  const mileageNow=currentMileage(book)
  const major=mileageNow!==null?Math.max(30000,Math.ceil(mileageNow/30000)*30000):null
  return <main className="page">
    <PageHeading title="Maintenance guide" book={book}>
      <External href={booklet()}>Subaru schedule</External><External href={manual()}>Owner’s manual</External>
    </PageHeading>
    <div className="page-content">
      <div className="guide-intro"><div><h3>{book.settings.use.length?'Adjusted for your driving':'Normal driving schedule'}</h3>
        <p>Use the earlier of time or mileage. A missing entry means the work needs verification.</p></div>
        <button className="secondary" onClick={()=>actions.dialog({name:'settings',section:'driving'})}><SlidersHorizontal/>Driving conditions</button>
      </div>
      {major===120000&&<div className="milestone"><BookOpen/><div><strong>120,000-mile service{mileageNow!==null&&mileageNow<major?' · '+number(major-mileageNow)+' mi away':''}</strong>
        <p>Check receipts for spark plugs, brake fluid and the engine air filter. Subaru also calls for checks of the drive belt, wheel bearings, brakes and differential oils. The normal schedule lists a CVT fluid inspection at 126,000 mi. Confirm the time limits too.</p></div>
        <External href={booklet()}>See page 28</External></div>}
      <div className="toolbar guide-tools">
        <SearchBox value={query} onChange={setQuery} shortcut/>
        <select aria-label="System" value={system} onChange={e=>setSystem(e.target.value)}><option value="">All systems</option>
          {systemIds.map(key=><option key={key} value={key}>{systems[key]}</option>)}</select>
        <select aria-label="Service status" value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All statuses</option>
          {['Due','Due soon','Check history','Tracked','On condition','Recorded'].map(v=><option key={v}>{v}</option>)}</select>
      </div>
      <div className="card table guide-table">
        <div className="table-head guide-row"><span>Part</span><span>Subaru interval</span><span>Last record</span><span>Next service or check</span><span>Status</span><span/></div>
        {items.map(({id,item,due})=>{
          const selected=expanded===id
          const last=due.last
          return <Fragment key={id}>
            <button className="guide-row table-row" aria-expanded={selected} onClick={()=>setExpanded(selected?null:id)}>
              <span className="guide-name"><img alt="" src={'/parts/'+item.system+'.webp'}/><strong>{item.name}</strong></span>
              <span>{ruleText(due.rule,!due.lastChange&&!(due.rule?.action==='Inspect'&&due.lastCheck))}{due.severe&&<small>Severe use</small>}</span>
              <span className="last-record">{last?<>{shortDate(last.date)}<small>{workFor(last,id)?.action}</small></>:'No record'}</span>
              <span className="next-record">{due.label==='Check history'?'Verify service history':due.rule?due.summary:'—'}</span>
              <Badge due={due}/><ChevronDown/>
            </button>
            {selected&&<div className="guide-detail">
              <div><h3>{item.name}</h3><p>{item.note}</p>{item.special&&<p>{item.special}</p>}
                {due.lastChange&&<p>Last change · {shortDate(due.lastChange.date)} {due.lastChange.mileage!==null&&' · '+mileage(due.lastChange.mileage)}</p>}
                {due.label==='Check history'&&<p>{due.summary}</p>}
                <External href={manual(item.page)}>Owner’s manual, p. {item.page}</External>
              </div>
              <div><h3>Before you approve work</h3><p>{item.shop}</p>
                <div className="detail-links"><button className="secondary" onClick={()=>actions.goto('vehicle',id)}><Box/>View in 3D</button>
                <button className="secondary" onClick={()=>actions.goto('log',id)}><History/>History</button>
                <button className="primary" onClick={()=>actions.dialog({name:'entry',part:id})}><Plus/>Log service</button></div>
              </div>
            </div>}
          </Fragment>
        })}
        {!items.length&&<div className="empty"><SearchX/><h3>No matching parts</h3><button className="link" onClick={()=>{setQuery('');setSystem('');setFilter('')}}>Clear filters</button></div>}
      </div>
      <p className="footnote">Based on the 2020 US Forester <External href={booklet()}>Warranty and Maintenance Booklet</External> and <External href={booklet(29)}>severe-use notes</External>. Reminders use recorded service dates and mileage. Inspect items are replaced according to condition.</p>
    </div>
  </main>
}
