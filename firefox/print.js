chrome.storage.local.get('printDoc').then(({printDoc:d})=>{
  if(!d)return
  document.title=archiveStem(d)
  const add=(tag,t)=>{const el=document.createElement(tag);el.textContent=t;document.body.append(el)}
  add('h1',archiveStem(d))
  add('p',archiveDate(d))
  for(const m of d.messages){add('h2',m.role);add('article',m.text)}
  chrome.storage.local.remove('printDoc')
  window.print()
})
