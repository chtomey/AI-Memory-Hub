function archiveStem(d){
  const clean=s=>s.replace(/[\\/:*?"<>|#^\[\]\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]+/gu,' ').replace(/\s+/gu,' ').replace(/^[ .-]+|[ .-]+$/gu,'')
  let title=clean(d.title||'').replace(/^(?:google gemini|gemini|chatgpt)\s+[-–—·]\s+|\s+[-–—·]\s+(?:google gemini|gemini|chatgpt)$/i,'')
  if(!title||/^(google gemini|gemini|chatgpt|new chat|untitled|新对话|新聊天|未命名|新的对话|gemini activity|[a-f0-9-]{16,})$/i.test(title)){
    title=clean((d.messages.find(m=>['user','transcript'].includes(m.role))||d.messages[0]).text.trim().split('\n')[0])
  }
  title=Array.from(title).slice(0,48).join('').replace(/[ .]+$/u,'')||'未命名对话'
  const date=new Date(d.at),pad=v=>String(v).padStart(2,'0')
  const stamp=date.getFullYear()+'-'+pad(date.getMonth()+1)+'-'+pad(date.getDate())+' '+[date.getHours(),date.getMinutes(),date.getSeconds()].map(pad).join('')
  return stamp+' - '+d.source+(d.messages[0].role==='transcript'?' 粘贴 - ':' 对话 - ')+title
}
