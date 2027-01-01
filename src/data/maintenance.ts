import { partInfo, type Action, type Condition, type PartId, type Rule } from './catalog'
import { type Finish } from '../data/finish'

export type Work = {part:PartId,action:Action}
export type Entry = {
  id: string
  date:string
  mileage:number|null
  shop:string
  cost:number|null
  notes:string
  work:Work[]
  reportId?:string
  page?:number
  kind?:'service'|'registration'
}
export type Settings = Finish & {
  seedRevision?:number
  mileage:number|null
  startDate:string
  use:Condition[]
  dashboard?: {
    asOf:string
    valueDate?:string
    recallDate?:string
    tradeIn?:number
    recalls?:number
    registration?:string
    brakeMonths?:number
    treadYears?:number
    tireName:string
    tireSize:string
    tread?:Array<number|null>
  }
}
export type Report = {
  id:string
  name:string
  imported:string
  file:Blob
}
export type Book = {
  settings: Settings
  entries: Entry[]
  reports: Report[]
}
export type Due = {
  label:'Due'|'Due soon'|'Tracked'|'Check history'|'On condition'|'Recorded'
  summary:string
  rule?:Rule
  date?:string
  miles?:number
  last?:Entry
  lastChange?:Entry
  lastCheck?:Entry
  byMileage?:boolean
  /** No qualifying service yet, so the initial interval applies. */
  first:boolean
  severe:boolean
}

export function today(now=new Date()){
  const offset=now.getTimezoneOffset()*60000
  return new Date(now.getTime()-offset).toISOString().slice(0,10)
}

export const number=(n:number)=>n.toLocaleString('en-US')
export const mileage=(value:number|null)=>value===null?'No mileage':number(value)+' mi'
export function dollars(amount:number){
  return amount.toLocaleString('en-US',{style:'currency',currency:'USD',minimumFractionDigits:amount%1?2:0})
}
export const shortDate=(date:string)=>new Date(date+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})
export const sortedEntries=(entries:Entry[])=>[...entries].sort((a,b)=>b.date.localeCompare(a.date)||(b.mileage??-1)-(a.mileage??-1))
export const latestMileage=(entries:Entry[])=>entries.reduce<number|null>((v,e)=>e.mileage==null?v:Math.max(v??0,e.mileage),null)
export const currentMileage=(book:Book)=> {
  const log=latestMileage(book.entries)
  return log===null?book.settings.mileage:Math.max(book.settings.mileage??0,log)
}

export function validDay(day:string){
  if(!/^\d{4}-\d{2}-\d{2}$/.test(day))return false
  const d=new Date(day+'T00:00:00Z')
  return !isNaN(d.getTime())&&d.toISOString().slice(0,10)===day
}

export function addMonths(date:string,count:number){
  const [year,month,day]=date.split('-').map(Number)
  const lastDay = new Date(Date.UTC(year,month+count,0)).getUTCDate()
  return new Date(Date.UTC(year,month-1+count,Math.min(lastDay,day))).toISOString().slice(0,10)
}

export function ruleText(rule?:Rule,first=true){
  if(!rule)return 'Based on condition'
  const [miles,months] = first&&rule.first?rule.first:[rule.miles,rule.months]
  const frequency=rule.milestone?'at':first&&rule.first?'first at':'every'
  const time=months ? ' or '+(months%12===0&&months>=48?months/12+' years':months+' mo'):''
  return rule.action+' '+frequency+' '+number(miles)+' mi'+time
}

// The owner tracks brake inspections and pad/rotor changes together.
// Preserve the original work for display, editing and CSV export. Neither
// axle's work restarts the other axle or the brake fluid reminder.
export function workFor(entry:Entry,id:PartId){
  const direct=entry.work.find(item=>item.part===id)
  if(direct||id!=='brakeCheck')return direct
  return entry.work.find(item=>['frontPads','rearPads','frontRotors','rearRotors'].includes(item.part)&&
    ['Replaced','Installed'].includes(item.action))
}
export function workLabel(entry:Entry,id:PartId){
  const work=workFor(entry,id)
  if(!work)return ''
  if(work.part===id)return work.action
  return partInfo(work.part).name.replace('brake ','')+' '+work.action.toLowerCase()
}
export function forecast(id:PartId,book:Book,now=today()):Due {
  const spec=partInfo(id).rule
  const severe=Boolean(spec?.severe&&spec.conditions?.some(key=>book.settings.use.includes(key)))
  const rule=severe?spec?.severe:spec
  const records=sortedEntries(book.entries.filter(e=>workFor(e,id)))
  const lastChange=records.find(e=>workFor(e,id)?.part===id&&['Installed','Replaced'].includes(workFor(e,id)!.action))
  const lastCheck=records.find(e=>workFor(e,id)!.action==='Inspected')
  // Prior inspections never restart a replacement interval. Installation of a
  // full set also starts a fresh rotation period, but is not logged as a rotation.
  const basis=records.find(e=>{
    const type=workFor(e,id)?.action
    return type==='Replaced'||type==='Installed'||
      (rule?.action==='Inspect'&&type==='Inspected')||
      (rule?.action==='Rotate'&&type==='Rotated')
  })
  const details={lastChange,lastCheck,last:records[0],rule,severe,first:!basis}
  if(!rule)return {...details,label:'On condition',summary:'No fixed replacement interval'}
  if(rule.milestone&&basis)return {...details,label:'Recorded',summary:'Replacement recorded. Check the booklet for later milestones.'}
  const [distance,months]=!basis&&rule.first?rule.first:[rule.miles,rule.months]
  const start=basis?.date||book.settings.startDate
  const date=start&&months?addMonths(start,months):undefined
  const miles=basis?(basis.mileage===null?undefined:basis.mileage+distance):distance
  const odometer=currentMileage(book)
  const mileageKnown=miles!=null && odometer!=null
  const reachedMiles=mileageKnown && odometer>=miles
  const reachedDate=date!=null&&date<=now
  const near=(mileageKnown&&odometer+750>=miles)||(date!=null&&date<=addMonths(now,1))
  const summary=[date&&shortDate(date),miles!=null?mileage(miles):date&&mileage(distance)+' after service'].filter(Boolean).join(' or ')
  if(!basis){
    const initial=book.settings.startDate||odometer!=null
    return {...details, label:'Check history',date,miles,summary:
      !initial?'No service history yet':reachedMiles||reachedDate?'Initial interval reached. Verify prior service.':'First interval · '+summary}
  }
  if(!summary)return {...details,label:'Check history',summary:'Add the service mileage to estimate the next interval.'}
  return {...details, date,miles,byMileage:reachedMiles,summary,label:reachedMiles||reachedDate?'Due':near?'Due soon':'Tracked'}
}

export const recordTitle=(entry:Entry)=>{
  if(entry.kind==='registration')return entry.notes.includes('Title issued')?'Title updated':'Registration renewed'
  if(!entry.work.length)return entry.notes.split('\n').find(s=>s!=='Vehicle serviced')?.slice(0,64)||'Vehicle serviced'
  const items=entry.work.map(i=>partInfo(i.part).name)
  const oil=entry.work.find(i=>i.part==='oil'&&i.action==='Replaced')&&entry.work.find(i=>i.part==='oilFilter'&&i.action==='Replaced')
  if(oil)return ['Oil & filter change',...entry.work.filter(i=>i.part!=='oil'&&i.part!=='oilFilter').map(i=>partInfo(i.part).name.toLowerCase())].join(' · ')
  if(entry.work.length===1)return items[0]+' · '+entry.work[0].action.toLowerCase()
  return items.join(', ')
}

export function historyKey(entry:Pick<Entry,'date'|'mileage'|'work'>){
  return [entry.date,entry.mileage,...entry.work.map(w=>w.part+'-'+w.action).sort()].join('|')
}

export type Timing='On time'|'Long gap'|'Unknown'
export function timeline(id:PartId,book:Book){
  const chosen=forecast(id,book)
  const rule=chosen.rule
  if(!rule)return []
  const entries=sortedEntries(book.entries).filter(entry=>{
    const action=workFor(entry,id)?.action
    return action==='Replaced'||action==='Installed'||(rule.action==='Rotate'&&action==='Rotated')||
      (rule.action==='Inspect'&&action==='Inspected')
  })
  return entries.slice(0,-1).map((entry,index)=>{
    const before=entries[index+1]
    const date=rule.months?addMonths(before.date,rule.months):undefined
    const distance=before.mileage===null||entry.mileage===null?null:entry.mileage-before.mileage
    const late=date?Math.round((Date.parse(entry.date)-Date.parse(date))/86400000):0
    const status:Timing=late>0||distance!==null&&distance>rule.miles?'Long gap':distance===null||distance<0?'Unknown':'On time'
    return {entry,before,date,distance,late,status}
  })
}
export function countdown(due:Due,odometer:number|null,now=today()){
  const {miles,date,rule}=due
  if(!rule||due.label==='Check history')return null
  const remaining=miles!=null&&odometer!=null?miles-odometer:null
  const days=date?Math.round((Date.parse(date)-Date.parse(now))/86400000):null
  const timeProgress=days!==null&&rule.months?1-days/(rule.months*30.4375):0
  const milesProgress=remaining!==null?1-remaining/rule.miles:0
  const timeText=days===null?'':days<=0?'Due now':days<31?days+' day'+(days===1?'':'s')+' left':Math.ceil(days/30.5)+' months left'
  const milesText=remaining===null?'':remaining<=0?'Mileage reached':number(remaining)+' mi left'
  return {percent:Math.min(100,Math.max(0,Math.round(100*Math.max(timeProgress,milesProgress)))),timeText,milesText,days,remaining}
}
