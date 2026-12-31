const $=id=>document.getElementById(id)
let chosen=null
$('save').onclick=async()=>{
  const text=$('body').value.trim(),source=$('source').value
  if(!text)return note('请粘贴文字')
  const title=$('title').value.trim()||text.split('\n')[0].slice(0,90)
  $('save').disabled=true
  try{
    const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify([source,title,text])))
    const id='paste-'+Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('')
    const data={source,id,title,at:Date.now(),schema:'aimh/1',messages:[{role:'transcript',text}]}
    const result=await chrome.runtime.sendMessage({save:data})
    note(result.note)
    if(result.ok){chosen=data;$('name').textContent=title;$('title').value='';$('body').value=''}
  }catch(e){note(e.message)}finally{$('save').disabled=false}
}
$('retry').onclick=async()=>{
  const all=Object.entries(await chrome.storage.local.get(null)).filter(([k])=>k.startsWith('chat:'))
  if(!all.length)return note('本地库没有记录')
  if(!confirm('重新下载 '+all.length+' 条本地记录至 AI-Memory 文件夹供同步。完成前请保持弹窗打开。'))return
  let n=0
  $('retry').disabled=true
  try{
    for(const [,save] of all){
      const r=await chrome.runtime.sendMessage({save})
      if(r.ok)n++
      note('已提交下载 '+n+' / '+all.length)
    }
  }catch(e){note(e.message)}finally{$('retry').disabled=false}
}
const note=t=>$('note').textContent=t
async function init(){
  for(const s of ['Gemini']){
    const key='auto'+s, auth='authorized'+s
    const row=document.createElement('label'), b=document.createElement('input')
    b.type='checkbox'; b.checked=!!(await chrome.storage.local.get(key))[key]
    row.append(b,' 自动监听 Gemini 对话变化');$('settings').append(row)
    b.onchange=async()=>{
      if(b.checked&&!confirm('仅限获准处理的对话。'+(s==='ChatGPT'?'OpenAI 个人版条款限制自动提取。':'请核对账号及平台规则。')+'确认已取得相应授权并开启自动归档？'))b.checked=false
      await chrome.storage.local.set({[key]:b.checked,[auth]:b.checked})
      note(b.checked?'自动归档已开启':'已暂停该平台')
    }
  }
  render()
}
async function render(){
  const data=await chrome.storage.local.get(null)
  const q=$('q').value.trim().toLowerCase()
  $('list').replaceChildren()
  for(const d of Object.keys(data).filter(k=>k.startsWith('chat:')).map(k=>data[k]).sort((a,b)=>b.at-a.at)){
    if(![d.source,d.title,...d.messages.map(m=>m.text)].join(' ').toLowerCase().includes(q))continue
    const b=document.createElement('button')
    b.textContent=(d.sent?'已下载 ':'待下载 ')+d.source+' · '+d.title
    b.onclick=()=>{chosen=d;$('name').textContent=d.title}
    $('list').append(b)
  }
}
$('q').oninput=render
chrome.storage.onChanged.addListener(render)
$('one').onclick=$('all').onclick=async e=>{
  const all=e.target.id==='all'
  const tabs=await chrome.tabs.query(all?{url:['https://gemini.google.com/*']}:{active:true,currentWindow:true})
  if(all&&tabs.length&&!confirm('将 '+tabs.length+' 个已打开页面中的可识别对话保存至本地及已配置的同步目标。请仅处理已获许可的内容。'))return
  const results=await Promise.all(tabs.map(t=>chrome.tabs.sendMessage(t.id,'save').catch(()=> '请刷新 Gemini 页面。GPT 请在上方粘贴')))
  note(results.length?Array.from(new Set(results)).map(x=>x+' × '+results.filter(y=>y===x).length).join(' · '):'没有打开的对话')
}
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
document.querySelectorAll('[data-f]').forEach(b=>b.onclick=async()=>{
  try{
    const d=chosen||await chrome.tabs.sendMessage((await chrome.tabs.query({active:true,currentWindow:true}))[0].id,'read')
    if(!d)return note('请打开对话或选择本地记录')
    const f=b.dataset.f
    const md='# '+archiveStem(d)+'\n\n'+archiveDate(d)+'\n\n'+d.messages.map(m=>'## '+m.role+'\n\n'+m.text).join('\n\n')
    const html='<!doctype html><meta charset="utf-8"><title>'+esc(archiveStem(d))+'</title><style>body{font:16px/1.7 system-ui;max-width:800px;margin:6% auto;padding:20px;overflow-wrap:anywhere}article{white-space:pre-wrap}h2{color:#10655a;break-after:avoid}</style><h1>'+esc(archiveStem(d))+'</h1><p>'+archiveDate(d)+'</p>'+d.messages.map(m=>'<h2>'+esc(m.role)+'</h2><article>'+esc(m.text)+'</article>').join('')
    const url=URL.createObjectURL(new Blob([f==='json'?JSON.stringify(d,null,2):f==='md'?md:html],{type:f==='md'?'text/markdown':f==='json'?'application/json':'text/html'}))
    if(f==='pdf'){
      await chrome.storage.local.set({printDoc:d})
      await chrome.tabs.create({url:chrome.runtime.getURL('print.html')})
    }else await chrome.downloads.download({url,filename:archiveStem(d)+'.'+f,saveAs:true})
  }catch(e){note(e.message)}
})
init()
