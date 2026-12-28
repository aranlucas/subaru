import { type Action, type PartId } from './catalog'
import { type Entry, type Work, today, validDay } from './maintenance'

export const MAX_REPORT_BYTES = 30*1024*1024

export function isPdf(file:Blob & {name?:string}) {
  return file.type==='application/pdf'||/\.pdf$/i.test(file.name||'')
}
export async function extractText(file:File){
  if(file.size>MAX_REPORT_BYTES)throw new Error('Choose a report smaller than 30 MB.')
  if(!isPdf(file)){
    if(!/\.(txt|csv)$/i.test(file.name)&&file.type!=='text/plain')throw new Error('Choose a PDF, TXT or CSV report.')
    return file.text()
  }
  const [pdfjs,worker]=await Promise.all([
    import('pdfjs-dist'),
    import('pdfjs-dist/build/pdf.worker.min.mjs?url'),
  ])
  pdfjs.GlobalWorkerOptions.workerSrc=worker.default
  const task=pdfjs.getDocument({data:await file.arrayBuffer(),stopAtErrors:false})
  try{
    const pdf=await task.promise
    if(pdf.numPages>160)throw new Error('This report is longer than 160 pages. Split the report into smaller PDFs.')
    const lines:string[]=[]
    let detailColumn:number|undefined
    let carCare=false
    for(let page=1;page<=pdf.numPages;page++){
      const doc=await pdf.getPage(page)
      const data=await doc.getTextContent()
      // PDF streams can draw columns out of order. Reconstruct reading
      // order geometrically, without sending the report to a service.
      const chunks=data.items.flatMap(item=>'str' in item&&item.str.trim()?
        [{text:item.str,x:item.transform[4],y:item.transform[5],end:item.transform[4]+item.width}]:[])
        .sort((a,b)=>b.y-a.y)
      const fullText=chunks.map(item=>item.text).join(' ')
      // Car Care's print view repeats its history as a narrow left menu.
      // The visit cards on the right are authoritative and may span pages.
      carCare ||= /service history\s*[-–—]\s*CARFAX Car Care|carfax\.com\/Service\/garage\/\d+\/service-history/i.test(fullText)
      if(carCare){
        const detail=chunks.find(c=>/^Services Performed/i.test(c.text))
        if(detail)detailColumn=detail.x-5
        lines.push('[[Page '+page+']]')
      }
      const rows:(typeof chunks)[]=[]
      for(const atom of chunks){
        if(carCare && (atom.x<(detailColumn??0) || atom.y<28||atom.y>doc.view[3]-29))continue
        const prev=rows.at(-1)
        if(prev&&Math.abs(prev[0].y-atom.y)<3.1)prev.push(atom)
        else rows.push([atom])
      }
      for(const row of rows){
        row.sort((a,b)=>a.x-b.x)
        lines.push(row.map((atom,i)=>{
          const gap=i?atom.x-row[i-1].end:0
          return (gap>12?'\t':gap>1?' ':'')+atom.text
        }).join(''))
      }
      doc.cleanup()
    }
    return lines.join('\n')
  }finally{
    await task.destroy()
  }
}

const dayLine = /^(?:[•\-–—]\s*)?(\d{1,2}[\/.-]\d{1,2}[\/.-](?:\d{4}|\d{2})|\d{4}-\d{1,2}-\d{1,2}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b/i
function toDay(raw:string) {
  if(/^[a-z]/i.test(raw)) {
    const t=new Date(raw+' 12:00:00')
    return isNaN(t.getTime())?'':today(t)
  }
  const v=raw.split(/[/.-]/)
  const [y,m,d]=v[0].length===4?v:[v[2],v[0],v[1]]
  return [y.length===2?'20'+y:y,m.padStart(2,'0'),d.padStart(2,'0')].join('-')
}
const patterns: [RegExp,PartId[]][]=[
  [/\b(?:engine )?oil (?:and|&|\/) (?:oil )?filter\b/,['oil','oilFilter']],
  [/\b(?:engine |motor )?oil\s+filter\b/,['oilFilter']],
  [/\b(?:engine |motor )?oil\b(?! (?:pan|seal|cooler|plug|leak|gasket|pressure|level|cap|drain))/,['oil']],
  [/\bspark plugs?\b/,['plugs']],
  [/\b(?:serpentine|accessor(?:y|ies)|drive) belts?\b/,['belt']],
  [/\bfuel filter\b/,['fuelFilter']],
  [/\bfuel (?:line|hose|system|connection)s?\b/,['fuelLines']],
  [/\b(?:cabin|pollen|hvac|a\/c|interior) (?:air )?filter\b/,['cabinFilter']],
  [/\b(?:engine )?air (?:cleaner|filter)\b/,['airFilter']],
  [/\b(?:front |windshield )?wiper (?:blade|rubber)s?\b/,['wipers']],
  [/\bwasher fluid\b/,['washer']],
  [/\b(?:12v )?battery\b(?! (?:cable|terminal|post|tray))/,['battery']],
  [/\balternator\b/,['alternator']],
  [/\bhead(?:light|lamp)s?\b/,['headlights']],
  [/\b(?:tail|rear|brake) ?lights?\b/,['tailLights']],
  [/\b(?:fuse|relay)s?\b/,['fuses']],
  [/\bbrake fluid\b/,['brakeFluid']],
  [/\bbrake (?:line|hose)s?\b/,['lines']],
  [/\b(?:emergency|parking) brake\b/,['parkingBrake']],
  [/\bcalipers?\b/,['calipers']],
  [/\b(?:transmission|cvt) fluid\b/,['cvt']],
  [/\b(?:drive\s*shaft|propeller shaft)s?\b/,['driveshaft']],
  [/\b(?:cv |axle )(?:axle|joint|boot|shaft)s?\b/,['axles']],
  [/\b(?:radiator |coolant )?hoses?\b/,['hoses']],
  [/\b(?:coolant|antifreeze)\b(?! (?:leak|tank|level|sensor))/,['coolant']],
  [/\bradiator\b/,['radiator']],
  [/\b(?:strut|shock absorber|shock)s?\b/,['struts']],
  [/\bcoil springs?\b/,['springs']],
  [/\b(?:control arm|ball joint|suspension)s?\b/,['controlArms']],
  [/\b(?:tie rod|steering)s?\b/,['steering']],
  [/\b(?:wheel bearing|hub assembly)s?\b/,['bearing']],
  [/\b(?:tire|tyre)s?\b(?! pressure (?:sensor|monitor))/,['tires']],
  [/\b(?:rim|wheel)s?\b/,['wheels']],
]
function detectLine(line:string):Work[]{
  const s=line.toLowerCase().replace(/\(s\)/g,'s').replace(/\s+/g,' ').trim()
  if(/\b(?:recommend(?:ed|ation)?|declined|deferred|due|estimate|needed|advised|not|no|next|may|failed|refused|previous|pending|scheduled)\b|[?]/.test(s))return []
  let action:Action|undefined
  if(/\b(?:replaced|changed|flushed|renewed|drained and filled|exchanged|oil change(?: performed| completed)?)\b/.test(s))action='Replaced'
  else if(/\b(?:installed|mounted)\b/.test(s))action='Installed'
  else if(/\b(?:rotated|tire rotation)\b/.test(s))action='Rotated'
  else if(/\b(?:topped (?:off|up)|filled|added)\b/.test(s))action='Topped up'
  else if(/\b(?:checked|tested|inspected|inspection|measured)\b/.test(s))action='Inspected'
  else if(/\b(?:repaired|resurfaced)\b/.test(s))action='Repaired'
  else if(/\bbalanced\b/.test(s))action='Balanced'
  else if(/\balign(?:ed|ment)\b/.test(s))return [{part:'wheels',action:'Aligned'}]
  else if(/\bserviced\b/.test(s))action='Serviced'
  if(!action)return []
  const pack = (ids:PartId[])=>ids.map(part=>({part,action:action!}))
  const front=/\bfront\b/.test(s)
  const rear=/\brear\b/.test(s)
  if(/\bbrakes? (?:checked|inspected)|brake inspection\b/.test(s))return pack(['brakeCheck'])
  if(s.includes('wiper')&&rear)return pack(['rearWiper'])
  if(/\b(?:pads?|rotors?|discs?)\b/.test(s)&&/brake|rotor/.test(s)){
    const ids:PartId[]=[]
    if(/\bpads?\b/.test(s)){
      if(front)ids.push('frontPads')
      if(rear)ids.push('rearPads')
    }
    if(/\brotors?|\bdiscs?\b/.test(s)){
      if(front)ids.push('frontRotors')
      if(rear)ids.push('rearRotors')
    }
    return pack(ids)
  }
  if(/differential/.test(s)){
    const ids:PartId[]=[]
    if(front)ids.push('frontDiff')
    if(rear)ids.push('rearDiff')
    return pack(ids)
  }
  if(/(?:key|fob|remote).*battery|brake light switch|tire pressure sensor|alignment check/.test(s))return []
  if(/(?:cooling system|antifreeze).*flush/.test(s))return pack(['coolant'])
  if(/(?:transmission|cvt).*flush/.test(s))return pack(['cvt'])
  if(/oil level/.test(s)&&action==='Inspected')return pack(['oil'])
  for(const [match,ids] of patterns)if(match.test(s))return pack(ids)
  return []
}

function readMileage(body:string){
  const text=body.split('\n').slice(0,5).join('\n')
  const unit=/\b(\d{1,3}(?:,\d{3})+|\d{1,7})\s*(miles?|mi\.?|km|kilometers?)\b/i.exec(text)
  const bare=/(?:^|\n)\s*(\d{1,3}(?:,\d{3})+|\d{1,6})(?=\s|$|,[a-z])/i.exec(text)
  const value=unit??bare
  if(!value)return null
  const n=Number(value[1].replaceAll(',',''))
  return unit&&/^k/i.test(unit[2])?Math.round(n/1.609344):n
}
export type Candidate = Omit<Entry,'id'> & {key:string,excerpt:string}
export function parseCarfax(text:string): Candidate[]{
  const care=parseCarCare(text)
  if(care.length)return care
  const result:Candidate[]=[]
  const blocks:{date:string,lines:string[]}[]=[]
  const clean=text.normalize('NFKC').replaceAll('\r','\n').replaceAll('\u00ad','').replaceAll('\u00a0',' ')
  for(const raw of clean.split(/\n+/)){
    const line=raw.trim()
    if(!line)continue
    const date=dayLine.exec(line)
    if(date){
      const day=toDay(date[1])
      blocks.push({date:day,lines:[line.slice(date[0].length).trim().replace(/^[|,]+/,'').trim()]})
    }else if(blocks.length)blocks.at(-1)!.lines.push(line)
  }
  for(const block of blocks){
    if(!validDay(block.date)||block.date>today())continue
    const body=block.lines.join('\n').split(/(?:glossary|CARFAX (?:Buyback|guarantee|report provided)|follow us)/i,1)[0]
    const fragments=body.split(/\n|[;•|·▪]|(?:^|\s)[\-–—]\s*|,\s+(?=[a-z])/i)
    const relevant:string[]=[]
    const work:Work[]=[]
    for(const fragment of fragments){
      const s=fragment.trim()
      if(!s)continue
      const matches=detectLine(s)
      if(matches.length||/\b(?:serviced|inspection completed|replaced|changed|rotated|repaired|flushed|checked|balanced|installed|resurfaced|maintenance performed)\b/i.test(s)){
        const comment=s.split('\t').at(-1)!.trim()
        if(!relevant.includes(comment))relevant.push(comment)
      }
      for(const item of matches){
        const existing=work.find(w=>w.part===item.part)
        if(!existing)work.push(item)
        else if(priority[item.action]>priority[existing.action])existing.action=item.action
      }
    }
    if(!relevant.length)continue
    const excerpt=body.slice(0,1500)
    const source=block.lines[0].split(/\t+|\s{3,}/).find(v=>/[a-z]{3}/i.test(v)&&!/(?:mileage|miles|vehicle|change|inspection|replaced|rotated|maintenance|checked|registration|title)/i.test(v))
    result.push({key:String(result.length),date:block.date,mileage:readMileage(body),shop:source?.slice(0,125)??'',
      cost:null,work,notes:relevant.join('\n').slice(0,3000),excerpt})
  }
  return result
}

const priority: Record<Action,number>={
  Replaced:9,Installed:8,Rotated:7,Repaired:6,Aligned:5,Balanced:4,
  'Topped up':3,Serviced:2,Inspected:1,
}

export const assumedReplacement = (notes:string)=>/replaced\s*(?:\/|or)\s*cleaned/i.test(notes)

function parseCarCare(text:string):Candidate[]{
  const clean=text.normalize('NFKC').replace(/\u00ad/g,'')
  if(!/Services Performed/i.test(clean))return []
  const lines=clean.split(/[\n\r]+/).map(s=>s.trim().replace(/\s+/g,' ')).filter(Boolean)
  const pages:number[]=[]
  let page=0
  for(const line of lines){
    const mark=/^\[\[Page (\d+)]]/.exec(line)
    if(mark)page=Number(mark[1])
    pages.push(page)
  }
  const events:Candidate[]=[]
  for(let i=0;i<lines.length;i++){
    const date=dayLine.exec(lines[i])
    if(!date)continue
    const first=lines.slice(i,i+6).findIndex(line=>/^Services Performed$/i.test(line))
    if(first===-1||lines.slice(i+1,i+first).some(l=>dayLine.test(l)))continue
    const iso=toDay(date[1])
    if(!validDay(iso)||iso>today())continue
    let start=i-1
    while(start>=0&&/^(Date|Odometer|Date Odometer|\[\[Page \d+]])$/i.test(lines[start]))start--
    for(let p=start;p>=Math.max(0,start-4);p--){
      if(lines[p].includes('(http')){start=p;break}
      if(/^(?:Add Note|Rate service|Upload Receipts)/i.test(lines[p]))break
    }
    let shop=(lines[start]??'').split('(http')[0].trim()
    if(/^\[\[|^Upload|\?intp|^https|^(?:Edit Record|Add Note)$/.test(shop))shop=''
    const description:string[]=[]
    const work:Work[]=[]
    for(let n=i+first+1;n<lines.length;n++){
      const value=lines[n]
      if(/^(?:Upload Receipts|Rate service|Add Note|Products|Date(?: Odometer)?$)|\(https?:/i.test(value)||dayLine.test(value))break
      if(/^\[\[Page \d+]]|^(?:Upload|Receipts|Add|a Service Record|Service History - CARFAX|Edit Record)/i.test(value))continue
      const line=value.replace(/\s*Edit Record\b/i,'').replace(/^[·•-]\s*/,'').trim()
      if(!line||description.includes(line))continue
      description.push(line)
      for(const item of detectLine(line)){
        const previous=work.find(w=>w.part===item.part)
        if(!previous)work.push(item)
        else if(priority[item.action]>priority[previous.action])previous.action=item.action
      }
    }
    if(!description.length)continue
    const notes=description.join('\n').replace(/when owner moved\nthe vehicle/,'when owner moved the vehicle')
    const registration=!work.length&&/registration issued|title issued|registration renewed/i.test(notes)
    const odometer=readMileage(lines.slice(i,i+first).join('\n').slice(date[0].length).trim())
    events.push({date:iso,mileage:odometer,shop:shop.slice(0,125),cost:null,work,notes,
      ...(pages[i]?{page:pages[i]}:{}),kind:registration?'registration':'service',
      key:String(events.length),excerpt:[shop,lines[i],notes].join('\n')})
  }
  return events
}

