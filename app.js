'use strict';
const $=s=>document.querySelector(s);
const box=$('#messages'), input=$('#prompt'), send=$('#send');
const history=[]; let busy=false;
function bubble(role,text,extra=''){const el=document.createElement('div');el.className=`message ${role} ${extra}`;el.textContent=text;box.append(el);box.scrollTop=box.scrollHeight;return el;}
function welcomeRemove(){const w=box.querySelector('.welcome');if(w)w.remove();}
async function submit(textOverride){if(busy)return;const text=(textOverride??input.value).trim();if(!text)return;busy=true;send.disabled=true;$('#error').textContent='';input.value='';input.style.height='auto';welcomeRemove();bubble('user',text);const pending=bubble('assistant','Pensando...','pending');try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,history})});const data=await res.json();if(!res.ok)throw new Error(data?.error?.message||'Não foi possível obter uma resposta.');pending.textContent=data.reply;pending.classList.remove('pending');history.push({role:'user',content:text},{role:'assistant',content:data.reply});if(history.length>16)history.splice(0,history.length-16);}catch(e){pending.textContent='';pending.remove();$('#error').textContent=e.message||'Falha de conexão. Tente novamente.';input.value=text;}finally{busy=false;send.disabled=false;input.focus();}}
$('#composer').addEventListener('submit',e=>{e.preventDefault();submit();});
input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,140)+'px';});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();submit();}});
document.querySelectorAll('[data-prompt]').forEach(b=>b.addEventListener('click',()=>submit(b.dataset.prompt)));
fetch('/api/health').then(r=>r.json()).then(d=>{$('#status-text').textContent=d.status==='ok'?'Sistema online':'Verifique o servidor';}).catch(()=>{$('#status-text').textContent='Sem conexão';});
