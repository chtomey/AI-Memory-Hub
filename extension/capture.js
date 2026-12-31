const source='Gemini'
function read(){
  const id=location.pathname.match(/\/app\/([\w-]+)/)?.[1]
  if(!id)return null
  const messages=[]
  for(const el of document.querySelectorAll('user-query, model-response')){
    const role=el.matches('user-query')?'user':'assistant'
    const parts=el.querySelectorAll(role==='user'?'.query-text':'message-content')
    const text=(parts.length?Array.from(parts,p=>p.innerText).join('\n\n'):el.innerText)?.trim()
    if(text)messages.push({role,text,id:el.dataset.messageId||''})
  }
  return messages.length?{schema:'aimh/1',source,id,title:document.title,messages,at:Date.now()}:null
}
let timer,last='',enabled=false
async function save(manual){
  const prefs=await chrome.storage.local.get(['authorized'+source,'auto'+source])
  if(!manual&&!prefs['authorized'+source])return '请先确认使用权限'
  if(!manual&&!prefs['auto'+source])return '暂停'
  const data=read()
  if(!data)return '没有识别到已加载的对话'
  const signature=JSON.stringify([data.id,data.messages])
  if(!manual&&signature===last)return '无变化'
  const res=await chrome.runtime.sendMessage({save:data})
  if(res.ok)last=signature
  return res.note
}
function changed(){
  clearTimeout(timer)
  if(enabled)timer=setTimeout(()=>save(false).catch(()=>{}),3500)
}
function setup(){
  chrome.storage.local.get('auto'+source,p=>{enabled=!!p['auto'+source];changed()})
}
chrome.storage.onChanged.addListener(ch=>{if(ch['auto'+source]||ch['authorized'+source])setup()})
chrome.runtime.onMessage.addListener((m,s,reply)=>{
  if(m==='read'){reply(read());return}
  if(m==='save'){save(true).then(reply).catch(e=>reply(e.message));return true}
})
new MutationObserver(changes=>{
  if(enabled&&changes.some(x=>x.target.parentElement?.closest('main,user-query,model-response')||x.type==='childList'))changed()
}).observe(document.body,{subtree:true,childList:true,characterData:true})
setup()
