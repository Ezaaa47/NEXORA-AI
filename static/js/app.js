const $ = s => document.querySelector(s);
const input=$("#promptInput"), send=$("#sendBtn"), messages=$("#messages"), welcome=$("#welcome");
let activeChat=null, busy=false;
function escapeHTML(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function addMessage(role,text){
  welcome.style.display="none";
  const el=document.createElement("div"); el.className="message "+role;
  el.innerHTML=(role==="assistant"?'<div class="message-avatar">✦</div>':'')+
    '<div class="bubble">'+escapeHTML(text)+'</div>';
  messages.appendChild(el); messages.scrollTop=messages.scrollHeight;
  el.scrollIntoView({behavior:"smooth",block:"end"});
}
function showTyping(){
 const el=document.createElement("div");el.className="message assistant";el.id="typing";
 el.innerHTML='<div class="message-avatar">✦</div><div class="bubble typing">NEXORA sedang berpikir<span class="dots"> ···</span></div>';messages.appendChild(el);el.scrollIntoView({behavior:"smooth"});return el;
}
async function sendMessage(text){
 if(busy||!text.trim())return;
 if(!window.NEXORA_LOGGED_IN){addMessage("assistant","Untuk menggunakan AI dan menyimpan riwayat, silakan login atau buat akun terlebih dahulu.");return;}
 busy=true;send.disabled=true;input.value="";resize();$("#charCount").textContent="0 / 12000";
 addMessage("user",text);const typing=showTyping();
 try{
  const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,chat_id:activeChat,mode:$("#modeSelect").value})});
  const data=await res.json();typing.remove();
  if(!res.ok)throw new Error(data.error||"Terjadi kesalahan.");
  activeChat=data.chat_id;addMessage("assistant",data.answer);loadHistory();
 }catch(e){typing.remove();addMessage("assistant","⚠ "+e.message);}
 finally{busy=false;send.disabled=false;input.focus();}
}
function resize(){input.style.height="auto";input.style.height=Math.min(input.scrollHeight,180)+"px";}
input.addEventListener("input",()=>{$("#charCount").textContent=input.value.length+" / 12000";resize();});
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();sendMessage(input.value);}});
send.addEventListener("click",()=>sendMessage(input.value));
document.querySelectorAll(".suggestion").forEach(b=>b.addEventListener("click",()=>{input.value=b.dataset.prompt;resize();sendMessage(input.value);}));
$("#newChat").addEventListener("click",()=>{activeChat=null;messages.innerHTML="";welcome.style.display="block";input.focus();});
$("#themeBtn").addEventListener("click",()=>{document.body.classList.toggle("light");localStorage.setItem("nexora-theme",document.body.classList.contains("light")?"light":"dark");});
if(localStorage.getItem("nexora-theme")==="light")document.body.classList.add("light");
$("#menuBtn").addEventListener("click",()=>$("#sidebar").classList.toggle("open"));
async function loadHistory(){
 if(!window.NEXORA_LOGGED_IN)return;
 const box=$("#historyList");
 try{const res=await fetch("/api/chats");const rows=await res.json();box.innerHTML="";
 if(!rows.length){box.innerHTML='<div class="history-empty">Belum ada percakapan.</div>';return;}
 rows.forEach(row=>{const b=document.createElement("button");b.className="history-entry";b.textContent=row.title;b.title=row.title;b.addEventListener("click",()=>openChat(row.id));box.appendChild(b);});
 }catch(e){box.innerHTML='<div class="history-empty">Gagal memuat riwayat.</div>';}
}
async function openChat(id){
 const res=await fetch("/api/chats/"+id);if(!res.ok)return;const data=await res.json();
 activeChat=id;messages.innerHTML="";welcome.style.display="none";
 data.messages.forEach(m=>addMessage(m.role==="assistant"?"assistant":"user",m.content));
 $("#sidebar").classList.remove("open");
}
loadHistory();
