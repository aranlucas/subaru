import { openDB } from 'idb'
import history from './history.json'
import { actions, conditions, partIds } from './catalog'
import { today, validDay, type Book, type Entry, type Report } from './maintenance'
import { factoryFinish, finishes } from '../vehicle/lighting'
import { MAX_REPORT_BYTES } from './carfax'

const key='forester'
const rearPadService:Entry={
  id:'owner-2026-12-28-rear-pads',date:'2026-12-28',mileage:null,shop:'',cost:null,
  kind:'service',notes:'Rear brake pads replaced. Confirmed by owner.',
  work:[{part:'rearPads',action:'Replaced'}],
}
// Only apply owner updates to a log still using this car's original history.
// A later edit or deletion must survive reloads and backup restores.
export function includeOwnerUpdates(book:Book):Book {
  if ((book.settings.seedRevision??0)>=1) return book
  const match=book.entries.some(e=>e.id===rearPadService.id||(e.date===rearPadService.date&&
    e.work.some(w=>w.part==='rearPads'&&['Replaced','Installed'].includes(w.action))))
  if(!match&&book.entries.some(e=>e.reportId==='car-care'&&e.id==='care-2026-12-26')){
    book.entries.unshift(structuredClone(rearPadService))
  }
  book.settings.seedRevision=1
  return book
}
export const emptyBook = ():Book=>({settings:{...factoryFinish,mileage:null,startDate:'',use:[]},entries:[],reports:[]})
export function initialBook():Book{
  const book=emptyBook()
  const asOf='2026-12-28'
  book.settings.historyCount=38
  book.settings.dashboard={asOf,tireName:'Michelin CrossClimate2',tireSize:'17-inch',strength:83,tradeIn:7510,recalls:0,brakeMonths:12,treadYears:4}
  book.entries=structuredClone(history) as Entry[]
  const copy=book.entries.map(e=>[e.date,e.mileage!=null?e.mileage+' mi':'Mileage unavailable',e.shop,'Page '+e.page,e.notes].join('\n')).join('\n\n')
  book.reports=[{id:'car-care',name:'CARFAX Car Care · Service history.txt',imported:asOf,
    file:new Blob(['Service history · '+asOf+'\n\n'+copy],{type:'text/plain'})}]
  return includeOwnerUpdates(book)
}
const connect=()=>openDB('forester-roadbook',1,{
  upgrade(db){db.createObjectStore('records')},
})
export async function readBook():Promise<{book:Book,version:number}>{
  const db=await connect()
  try{
    const saved=await db.get('records',key)
    if(!saved)return {book:initialBook(),version:0}
    return {book:includeOwnerUpdates(saved.book),version:saved.version}
  }
  finally{db.close()}
}
export async function saveBook(book:Book,version:number){
  const db=await connect()
  try{
    const tx=db.transaction('records','readwrite')
    const saved=await tx.store.get(key)
    if((saved?.version??0)!==version)throw new Error('This log changed in another tab. Reload to see the latest records before saving.')
    await tx.store.put({version:version+1,book},key)
    await tx.done
    return version+1
  }finally{db.close()}
}

export function download(blob:Blob,name:string){
  const target=document.createElement('a')
  const url=URL.createObjectURL(blob)
  target.href=url
  target.download=name
  target.click()
  setTimeout(()=>URL.revokeObjectURL(url),60000)
}
const maxBytes=240*1024*1024
const encodeExtension=(f:Blob)=>f.type==='application/pdf'?'pdf':'txt'
const fileKey=(r:Report)=>'reports/'+r.id+'.'+encodeExtension(r.file)
export async function makeBackup(book:Book){
  const {zipSync,strToU8}=await import('fflate')
  const reports=book.reports.map(r=>({id:r.id,name:r.name,imported:r.imported,type:encodeExtension(r.file)}))
  const info={format:'roadbook-1',settings:book.settings,entries:book.entries,reports}
  const files:Record<string,Uint8Array>={'roadbook.json':strToU8(JSON.stringify(info,null,2))}
  let size=files['roadbook.json'].length
  for(const report of book.reports){
    size+=report.file.size
    if(size>maxBytes)throw new Error('This archive would exceed 240 MB. Download and remove older attachments first.')
    files[fileKey(report)] = new Uint8Array(await report.file.arrayBuffer())
  }
  return new Blob([new Uint8Array(zipSync(files,{level:0}))],{type:'application/zip'})
}

function isDashboard(d:NonNullable<Book['settings']['dashboard']>){
  return d&&validDate(d.asOf)&&typeof d.tireName==='string'&&typeof d.tireSize==='string'&&
    [d.tradeIn,d.strength,d.recalls,d.brakeMonths,d.treadYears].every(v=>v===undefined||validMiles(v))&&
    [d.recallDate,d.valueDate].every(v=>v===undefined||validDate(v))&&
    (!d.registration||validDay(d.registration))&&
    (!d.tread||Array.isArray(d.tread)&&d.tread.length===4&&d.tread.every(n=>n===null||Number.isFinite(n)&&n>=0&&n<=32))
}
const isId=(id:string)=>typeof id==='string'&&/^[a-zA-Z0-9_-]{1,85}$/.test(id)
const validMiles=(v:unknown)=>v===null||(typeof v==='number'&&Number.isInteger(v)&&v>=0&&v<10000000)
const validDate=(date:string)=>typeof date==='string'&&validDay(date)&&date<=today()
export function isEntry(e:Entry):boolean{
  return e!=null&&isId(e.id)&&validDate(e.date)&&validMiles(e.mileage)
    &&(e.cost===null||Number.isFinite(e.cost)&&e.cost>=0&&e.cost<10000000)
    &&typeof e.shop==='string'&&typeof e.notes==='string'
    &&Array.isArray(e.work)&&e.work.every(w=>w&&partIds.includes(w.part)&&actions.includes(w.action))
    &&(e.work.length>0||e.notes.trim().length>0)
    &&new Set(e.work.map(w=>w.part)).size===e.work.length
    &&(e.reportId===undefined||isId(e.reportId))
    &&(e.kind===undefined||e.kind==='registration'||e.kind==='service')
    &&(e.page===undefined||(Number.isInteger(e.page)&&e.page>0&&e.page<=160))
}

export async function restoreBackup(file:Blob):Promise<Book>{
  const {unzipSync,strFromU8}=await import('fflate')
  if(file.size>maxBytes+1024*1024)throw Error('Archive too large.')
  let sum=0
  const files=unzipSync(new Uint8Array(await file.arrayBuffer()),{filter:(f)=>{
    if(f.name!=='roadbook.json'&&!/^reports\/[a-zA-Z0-9_-]+\.(pdf|txt)$/.test(f.name))return false
    sum+=f.originalSize
    if(sum>maxBytes||f.originalSize>MAX_REPORT_BYTES)throw new Error('The report archive is too large.')
    return true
  }})
  const invalid=()=>new Error('Invalid Roadbook backup. Your saved log has not changed.')
  const raw=files['roadbook.json']
  if(!raw)throw invalid()
  const data=JSON.parse(strFromU8(raw))
  const settings:Book['settings']=data?.settings
  if(data?.format!=='roadbook-1'||!settings||!validMiles(settings.mileage)||
     !(settings.startDate===''||validDate(settings.startDate))||
     !Array.isArray(settings.use)||!settings.use.every(c=>Object.hasOwn(conditions,c))||
     (settings.dashboard!==undefined&&!isDashboard(settings.dashboard))||
     (settings.historyCount!==undefined&&!validMiles(settings.historyCount))||
     (settings.seedRevision!==undefined&&!validMiles(settings.seedRevision))||
     !Object.hasOwn(finishes,settings.paint)||typeof settings.lamps!=='boolean'||
     !Number.isFinite(settings.tint)||settings.tint<0||settings.tint>100||
     !['Black','Graphite','Silver'].includes(settings.wheels)||
     !Array.isArray(data.entries)||!data.entries.every(isEntry)||!Array.isArray(data.reports))throw invalid()
  const reports:Report[]=data.reports.map((r:Report&{type:string})=>{
    if(!r||!isId(r.id)||typeof r.name!=='string'||!validDate(r.imported)||!['pdf','txt'].includes(r.type))throw invalid()
    const content=files['reports/'+r.id+'.'+r.type]
    if(!content)throw invalid()
    const file=new Blob([new Uint8Array(content)],{type:r.type==='pdf'?'application/pdf':'text/plain'})
    return {id:r.id,name:r.name,imported:r.imported,file}
  })
  const ids=new Set(reports.map(r=>r.id))
  if(new Set(data.entries.map((e:Entry)=>e.id)).size!==data.entries.length||ids.size!==reports.length||
     data.entries.some((e:Entry)=>e.reportId&&!ids.has(e.reportId)))throw invalid()
  return {entries:data.entries,settings,reports}
}

