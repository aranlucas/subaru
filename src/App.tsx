import { useEffect,useState,lazy,Suspense,useRef } from 'react'
import { BookOpen,CarFront,CheckCircle2,History,LayoutDashboard,Plus,Settings,X } from 'lucide-react'
import Vehicle from './components/Vehicle'
import { failure,type Actions,type ModalState,type Page } from './components/common'
import { initialBook,readBook,saveBook } from './data/store'
import {partIds,type PartId} from './data/catalog'
import type {Book} from './data/maintenance'
import Dashboard from './components/Dashboard'
import Guide from './components/Guide'
import ServiceLog from './components/ServiceLog'

const Dialogs=lazy(()=>import('./components/Dialogs'))
const links=[
  ['vehicle','Vehicle',CarFront],['dashboard','Dashboard',LayoutDashboard],
  ['log','Service log',History],['guide','Maintenance guide',BookOpen],
] as const

function route(){
  const [tab,selected]=location.hash.slice(1).split('/')
  const page=links.find(([id])=>tab===id)?.[0]??'vehicle'
  const part=partIds.find(id=>id===selected)??null
  return {page,part}
}
export default function App(){
  const [{page,part},setRoute]=useState(route)
  const [modal,setModal]=useState<ModalState|null>(null)
  const [data,setData]=useState<{book:Book,version:number}>(()=>({book:initialBook(),version:-1}))
  const [busy,setBusy]=useState(false)
  const [notice,setNotice]=useState<{message:string,error?:boolean}>()
  const saving=useRef(false)
  const [viewed,setViewed]=useState(page==='vehicle')
  const {book,version}=data
  useEffect(()=>{
    let canceled=false
    readBook().then(state=>{if(!canceled)setData(state)}).catch(()=>setNotice({error:true,message:'Browser storage unavailable. Allow site storage and reload to save changes.'}))
    const update=()=>{const next=route();setRoute(next);if(next.page==='vehicle')setViewed(true);setModal(null);window.scrollTo({top:0})}
    window.addEventListener('hashchange',update)
    return ()=>{canceled=true;window.removeEventListener('hashchange',update)}
  },[])
  useEffect(()=>{
    if(!notice||notice.error)return
    const timer=setTimeout(()=>setNotice(undefined),3800)
    return ()=>clearTimeout(timer)
  },[notice])
  const actions:Actions={
    dialog:setModal,busy:busy||version<0,
    close:()=>{if(!saving.current)setModal(null)},
    goto(page,id){
      location.hash=page+(id?'/'+id:'')
      setModal(null)
    },
    async save(book,message){
      if(saving.current||version<0)return false
      saving.current=true
      setBusy(true)
      try{
        const next=await saveBook(book,version)
        setData({book,version:next})
        setNotice({message})
        setModal(null)
        return true
      }catch(error){
        setNotice({message:failure(error),error:true})
        return false
      }finally{
        saving.current=false
        setBusy(false)
      }
    },
  }
  const services={book,actions}
  return <>
    <header className="topbar">
      <a className="brand" href="#vehicle"><img src="/roadbook.svg" alt=""/>Roadbook</a>
      <nav aria-label="Main navigation">{links.map(([id,label,Icon])=><a key={id} href={'#'+id} aria-current={id===page?'page':undefined}>
        <Icon/><span>{label}</span></a>)}</nav>
      <div className="tools">
        <button className="primary" onClick={()=>setModal({name:'entry',part:part??undefined})}><Plus/>Log service</button>
        <button className="icon" title="Settings" aria-label="Settings" onClick={()=>setModal({name:'settings'})}><Settings/></button>
      </div>
    </header>
    {viewed&&<Vehicle {...services} active={page==='vehicle'} part={page==='vehicle'?part:null}/>}
    {page==='dashboard'&&<Dashboard {...services}/>}
    {page==='log'&&<ServiceLog key={part} {...services} part={part}/>}
    {page==='guide'&&<Guide key={part} {...services} part={part}/>}
    {modal&&<Suspense fallback={null}><Dialogs {...services} state={modal}/></Suspense>}
    {notice&&<div className={'notice'+(notice.error?' error':'')} role={notice.error?'alert':'status'}>
      {!notice.error&&<CheckCircle2/>}{notice.message}<button className="icon" aria-label="Dismiss" onClick={()=>setNotice(undefined)}><X/></button></div>}
  </>
}
