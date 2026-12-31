function archiveStem(d){
  const clean=s=>s.replace(/[\\/:*?"<>|#^\[\]\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]+/gu,' ').replace(/\s+/gu,' ').replace(/^[ .-]+|[ .-]+$/gu,'')
  let title=clean(d.title||'').replace(/^(?:google gemini|gemini|chatgpt)\s+[-–—·]\s+|\s+[-–—·]\s+(?:google gemini|gemini|chatgpt)$/i,'')
  if(!title||/^(google gemini|gemini|chatgpt|new chat|untitled|新对话|新聊天|未命名|新的对话|gemini activity|[a-f0-9-]{16,})$/i.test(title)){
    title=clean((d.messages.find(m=>['user','transcript'].includes(m.role))||d.messages[0]).text.trim().split('\n')[0])
  }
  const first=(d.messages.find(m=>['user','transcript'].includes(m.role))||d.messages[0]).text.trim().split('\n')[0]
  if(title===clean(first))title=title.replace(/^(?:你说|您说|You said|用户|请问|请帮我|帮我|我想了解|我想知道|请你)[：:，, ]*/u,'').split(/[。！？；]/u)[0]
  title=Array.from(title).slice(0,24).join('').replace(/^[ .-]+|[ .-]+$/gu,'')||'未命名对话'
  return /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(title)?'_'+title:title
}
function archiveDate(d){
  const t=new Date(d.at),pad=v=>String(v).padStart(2,'0')
  return '归档日期 '+t.getFullYear()+'-'+pad(t.getMonth()+1)+'-'+pad(t.getDate())
}
