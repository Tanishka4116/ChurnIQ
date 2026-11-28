const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const charts={};
const NAV=[["dashboard","Dashboard","fa-gauge"],["analytics","Customer Analytics","fa-users"],["churn","Churn Prediction","fa-user-minus"],["regression","Monthly Charges Prediction","fa-dollar-sign"],
 ["models","Model Performance","fa-chart-column"],["segments","Customer Segmentation","fa-layer-group"],["reports","Reports","fa-file-lines"],["settings","Settings","fa-gear"]];
const INIT={};
function mkChart(id,cfg){charts[id]&&charts[id].destroy();cfg.options={responsive:true,maintainAspectRatio:false,...cfg.options};cfg.options.font={size:10,...cfg.options.font};charts[id]=new Chart(document.getElementById(id),cfg)}
function toast(m,t=""){const e=document.createElement("div");e.className="toast "+t;e.textContent=m;$("#toasts").append(e);setTimeout(()=>e.remove(),3200)}
function buildForm(id,fields){$(id).innerHTML=fields.map(f=>`<div><label>${f.l}</label>${f.o?`<select name="${f.k}"><option value="">Select…</option>${f.o.map(o=>`<option>${o}</option>`).join("")}</select>`:`<input name="${f.k}" type="number" min="${f.min}" max="${f.max}" placeholder="e.g. 12">`}<span class="err-msg"></span></div>`).join("")}
function readForm(id,fields){let ok=true,d={};fields.forEach(f=>{const el=$(`${id} [name=${f.k}]`),v=el.value.trim();let m="";
 if(v==="")m="Required";else if(f.t==="number"&&(isNaN(v)||+v<f.min||+v>f.max))m=`Enter ${f.min}–${f.max}`;
 el.classList.toggle("bad",!!m);el.nextElementSibling.textContent=m;if(m)ok=false;d[f.k]=v});
 if(!ok){toast("Please fix the highlighted fields","err");return null}return d}
function badge(t,c){return`<span class="badge ${c}">${escapeHTML(t)}</span>`}
function escapeHTML(value){return String(value==null?"":value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function download(name,text,type){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click()}
function route(){const p=NAV.find(n=>n[0]===location.hash.slice(1))?location.hash.slice(1):"dashboard";
 $$(".page").forEach(s=>s.classList.toggle("active",s.id===p));$$("#nav a").forEach(a=>a.classList.toggle("active",a.dataset.p===p));
 $("#pageTitle").textContent=NAV.find(n=>n[0]===p)[1];document.body.classList.remove("open");INIT[p]&&INIT[p]();window.scrollTo(0,0)}
function boot(){$("#nav").innerHTML=NAV.map(n=>`<a href="#${n[0]}" data-p="${n[0]}"><i class="fa-solid ${n[2]}"></i><span>${n[1]}</span></a>`).join("");
 $("#collapse").onclick=()=>document.body.classList.toggle("collapsed");$("#menuBtn").onclick=()=>document.body.classList.add("open");$("#overlay").onclick=()=>document.body.classList.remove("open");
 $("#bell").onclick=()=>toast("No new notifications");$("#mClose").onclick=()=>$("#modal").classList.remove("open");$("#modal").onclick=e=>e.target.id==="modal"&&$("#modal").classList.remove("open");
 const c=API.cfg();$("#setMode").value=c.mode;$("#setUrl").value=c.url;
 $("#setSave").onclick=()=>{localStorage.setItem("apiCfg",JSON.stringify({mode:$("#setMode").value,url:$("#setUrl").value.trim()}));toast("Settings saved")};
 $("#setTest").onclick=async()=>{if(API.cfg().mode==="mock")return toast("Mock mode – no backend to test");try{await API.call("/api/health");toast("Backend reachable")}catch(e){toast("Cannot reach backend: "+e.message,"err")}};
 window.addEventListener("hashchange",route);route()}
