const API_BASE="/api";
const token=()=>localStorage.getItem("lider_token");
async function api(path,opt={}){
 const h={...(opt.body instanceof FormData?{}:{"Content-Type":"application/json"}),...(token()?{"Authorization":"Bearer "+token()}:{}),...(opt.headers||{})};
 const r=await fetch(API_BASE+path,{...opt,headers:h}); let d=null; try{d=await r.json()}catch(e){}
 if(r.status===401){localStorage.removeItem("lider_token");location.href="login.html";return}
 if(!r.ok) throw Error(d?.detail||"Ошибка сервера"); return d;
}
async function protect(role){if(!token()){location.href="login.html";return null}let u=await api("/auth/me");updateNotifyBadge();if(role&&u.role!==role){location.href=u.role==="admin"?"admin.html":"lichnyy_kabinet.html";return null}return u}
function logout(){localStorage.removeItem("lider_token");location.href="login.html"}
function esc(x){return String(x??"").replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]))}
async function unreadCount(){try{let a=await api("/notifications");return a.filter(x=>!x.read).length}catch(e){return 0}}
function toast(t){let x=document.getElementById("toast");if(!x){x=document.createElement("div");x.id="toast";x.className="toast";document.body.appendChild(x)}x.textContent=t;x.classList.add("show");setTimeout(()=>x.classList.remove("show"),2200)}


async function updateNotifyBadge(){

    try{

        let data = await api("/notifications/unread-count");

        let badge=document.getElementById("notifyBadge");

        if(!badge) return;

        if(data.count>0){
            badge.textContent=data.count;
            badge.style.display="inline-flex";
        }
        else{
            badge.style.display="none";
        }

    }catch(e){}

}









