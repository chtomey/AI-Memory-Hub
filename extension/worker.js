if(typeof importScripts==='function')importScripts('naming.js')
const pending=new Map()
async function archive(data,sender){
  const local=sender.url===chrome.runtime.getURL('popup.html')
  if(!local && !(new URL(sender.url).origin==='https://gemini.google.com' && data.source==='Gemini'))throw Error('来源错误')
  if(!['ChatGPT','Gemini'].includes(data.source)||!/^[\w-]{1,160}$/.test(data.id)||data.schema!=='aimh/1')throw Error('格式错误')
  const {sent,...snapshot}=data
  data=snapshot
  const key='chat:'+data.source+':'+data.id
  const old=(await chrome.storage.local.get(key))[key]
  const body=JSON.stringify(data.messages)
  if(!local && old && JSON.stringify(old.messages)===body && old.sent)return {ok:true,note:'已下载过。若未同步，请用补交按钮'}
  const filename='AI-Memory/'+archiveStem(data)+'.aimemory.json'
  const url='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(data))
  await chrome.storage.local.set({[key]:{...data,sent:false}})
  const n=await chrome.downloads.download({url,filename,saveAs:false,conflictAction:'uniquify'})
  await chrome.storage.local.set({['job:'+n]:{key,at:data.at}})
  await finish(n)
  return {ok:true,note:'已提交下载。桌面程序接收后同步，下载完成不代表已上云'}
}
async function finish(n){
  const k='job:'+n, job=(await chrome.storage.local.get(k))[k]
  if(!job)return
  const d=(await chrome.downloads.search({id:n}))[0]
  if(!d||d.state==='in_progress')return
  const item=(await chrome.storage.local.get(job.key))[job.key]
  if(item&&item.at===job.at){
    item.sent=d.state==='complete'
    await chrome.storage.local.set({[job.key]:item})
  }
  await chrome.storage.local.remove(k)
}
chrome.downloads.onChanged.addListener(d=>{if(d.state)finish(d.id)})
chrome.runtime.onMessage.addListener((msg,sender,reply)=>{
  if(!msg.save)return
  const k=msg.save.source+msg.save.id
  const p=(pending.get(k)||Promise.resolve()).then(()=>archive(msg.save,sender)).catch(e=>({ok:false,note:e.message}))
  pending.set(k,p)
  p.then(result=>{if(pending.get(k)===p)pending.delete(k);reply(result)})
  return true
})
