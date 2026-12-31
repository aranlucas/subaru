import {useState} from 'react'
import {CalendarCheck,ChevronRight,CircleCheck,CircleDot,History,ShieldCheck,Tag,Upload} from 'lucide-react'
import {booklet,parts,type PartId} from '../data/catalog'
import {currentMileage,forecast,shortDate,mileage,dollars,number,sortedEntries,timeline,countdown,workLabel} from '../data/maintenance'
import {maintenancePlan} from '../data/plan'
import {External,PageHeading,type Context} from './common'

const tracked=[['oil','Oil & filter change'],['tires','Tire rotation'],['brakeCheck','Brake inspection'],['airFilter','Engine air filter'],['cabinFilter','Cabin air filter']] as const
export default function Dashboard({book,actions}:Context){
  const dashboard=book.settings.dashboard
  const reading=currentMileage(book)
  const events=sortedEntries(book.entries)
  const service=events.filter(entry=>entry.kind!=='registration')
  const registration=events.find(entry=>entry.kind==='registration'&&/Registration/i.test(entry.notes))
  const tire=forecast('tires',book).lastChange
  const count=timeline('oil',book)
  const met=count.filter(t=>t.status==='On time').length
  const incomplete=count.filter(t=>t.status==='Unknown').length
  const [choice,setChoice]=useState<PartId>('oil')
  const history=timeline(choice,book)
  const rows=history.map(t=>t.status)
  const date=dashboard?.asOf
  const {stops:[next]}=maintenancePlan(book)
  const edit=(field:'tires'|'registration'|'recalls'|'value')=>actions.dialog({name:'tracking',field})
  const measured=dashboard?.tread?.filter((n):n is number=>n!==null)??[]
  return <main className="page">
    <PageHeading title="Dashboard" book={book}>
      <button className="secondary" onClick={()=>actions.dialog({name:'import'})}><Upload/>Import CARFAX</button>
      <button className="secondary" onClick={()=>actions.dialog({name:'settings'})}>Update mileage<ChevronRight/></button>
    </PageHeading>
    <div className="page-content">
      {next&&<div className="milestone dash-next"><CalendarCheck/><div><strong>Next: {number(next.miles)}-mile service{next.date?' · around '+shortDate(next.date):''}</strong>
        <p>{next.items.filter(i=>i.status!=='covered').length} items to do or verify. {next.items.filter(i=>i.status==='covered').length} aren’t due yet by your records.</p></div>
        <button className="link" onClick={()=>actions.goto('plan')}>Plan and get quotes<ChevronRight/></button></div>}
      <div className="summary-stats card">
        <button onClick={()=>actions.goto('log')}><span><History/>Service visits</span><strong>{service.length}</strong><small>{events.length-service.length} title or registration records</small></button>
        <a href="#intervals" onClick={e=>{e.preventDefault();setChoice('oil');document.getElementById('intervals')?.scrollIntoView({behavior:'smooth'})}}><span><CircleCheck/>Oil changes on time</span><strong>{met} <em>of {count.length} intervals</em></strong><small>{count.length-met-incomplete} long gaps · {incomplete} unknown</small></a>
        <button onClick={()=>edit('value')}><span><Tag/>Trade-in estimate</span><strong>{dashboard?.tradeIn!=null?dollars(dashboard.tradeIn):'Add value'}</strong><small>Pending inspection{date?' · '+shortDate(dashboard?.valueDate??date):''}</small></button>
        <button onClick={()=>edit('recalls')}><span><ShieldCheck/>Open recalls</span><strong>{dashboard?.recalls??'Check'}</strong><small>{date?'As reported '+shortDate(dashboard?.recallDate??date):'Check with NHTSA'}</small></button>
      </div>
      <div className="dash-grid">
        <section className="card reminders">
          <div className="card-title"><h2>Maintenance</h2><button className="link" onClick={()=>actions.goto('guide')}>All parts<ChevronRight/></button></div>
          {tracked.map(([id,label])=>{
            const due=forecast(id,book)
            const timer=countdown(due,reading)
            return <button className="reminder" key={id} onClick={()=>actions.goto('guide',id)}>
              <img alt="" src={'/parts/'+parts[id].system+'.webp'}/>
              <span className="reminder-body"><strong>{label}</strong>
                <span className={'bar '+(due.label==='Due'?'over':'')}><i style={{width:(timer?.percent??0)+'%'}}/></span>
                <small>{id==='brakeCheck'&&due.last?workLabel(due.last,id)+' · '+shortDate(due.last.date):due.label==='Check history'?'Verify last service':due.summary}</small></span>
              <span className={'balance '+(due.label==='Due'?'orange':'')}>{due.label==='Due'?'Review now':timer?.timeText||due.label}
                <small>{timer?.milesText||(due.date&&shortDate(due.date))}</small></span>
              <ChevronRight/>
            </button>
          })}
          <p className="small">Brake reminders restart after an inspection or a pad or rotor replacement. Each axle has its own service history.</p>
        </section>
        <div className="dash-side">
          <section className="card tire-card">
            <div className="card-title"><h2>Tires</h2><button className="link" onClick={()=>edit('tires')}>Update details<ChevronRight/></button></div>
            <div className="installed"><img alt="" src="/parts/wheels.webp"/><div><h3>{dashboard?.tireName||'Add your tires'}</h3><p>{dashboard?.tireSize}</p>
              {tire&&<button className="text" onClick={()=>actions.dialog({name:'entry',entry:tire})}>Installed {shortDate(tire.date)}<br/>{mileage(tire.mileage)}</button>}</div></div>
            <div className="stat-line"><span>Since installation</span><strong>{tire?.mileage!=null&&reading!==null?mileage(reading-tire.mileage):'Unknown'}</strong></div>
            <div className="stat-line"><span>Lowest measured tread</span><strong>{measured.length?Math.min(...measured)+'/32 in':'Add depths'}</strong></div>
            {dashboard?.treadYears!==undefined&&date&&<p className="small">CARFAX estimated {dashboard.treadYears} years of tread life on {shortDate(date)}. Check actual depth and wear at all four wheels.</p>}
            <button className="secondary" onClick={()=>actions.dialog({name:'entry',part:'tires',action:'Installed'})}><CircleDot/>Log new tires</button>
          </section>
          <section className="card registration">
            <div className="card-title"><h2>Registration</h2><button className="link" onClick={()=>edit('registration')}>{dashboard?.registration?'Edit':'Start tracking'}<ChevronRight/></button></div>
            <p>{dashboard?.registration?'Expires '+shortDate(dashboard.registration):'Expiration date unknown'}</p>
            <p className="small">{registration?'Last recorded renewal · '+shortDate(registration.date):'No renewal in the log'}</p>
          </section>
        </div>
      </div>
      <section className="card timing" id="intervals">
        <div className="card-title"><h2>Was service on time?</h2>
          <select aria-label="History item" value={choice} onChange={e=>setChoice(e.target.value as PartId)}>
            {tracked.map(([id,label])=><option key={id} value={id}>{label}</option>)}<option value="rearPads">Rear brake pads</option><option value="frontPads">Front brake pads</option>
          </select>
        </div>
        <p className="small">Each interval runs from one recorded visit to the next. A gap can mean a missing receipt. A visit counts as on time when it meets both the time and mileage limits in the <External href={booklet()}>Subaru schedule</External>.</p>
        {history.length?<><div className="history-stats">
          {['On time','Long gap','Unknown'].map(status=><span key={status}><i className={'status-dot '+status.split(' ')[0]}/><b>{rows.filter(s=>s===status).length}</b> {status==='Long gap'?'long gaps':status.toLowerCase()}</span>)}
        </div>
        <div className="timing-row table-head"><span>Visit</span><span>Previous</span><span>Miles driven</span><span>Time limit</span><span>Result</span></div>
        {history.map(t=><button className="timing-row table-row" key={t.entry.id} onClick={()=>actions.dialog({name:'entry',entry:t.entry})}>
          <span>{shortDate(t.entry.date)}</span><span>{shortDate(t.before.date)}</span><span>{t.distance===null?'Unavailable':mileage(t.distance)}</span><span>{t.late>0?t.late+' days late':t.late===0?'On date':-t.late+' days early'}</span>
          <span className={'badge '+(t.status==='On time'?'ok':t.status==='Long gap'?'warn':'')}>{t.status}</span>
        </button>)}</>:<p className="footnote">Two completed visits are needed to compare intervals.</p>}
      </section>
    </div>
  </main>
}

