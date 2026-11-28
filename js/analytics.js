const A={page:1,per:10,sort:"id",dir:1},COLS=[["id","Customer ID"],["Gender","Gender"],["Senior","Senior"],["Partner","Partner"],["Dependents","Dependents"],["Tenure","Tenure"],["Internet","Internet"],["Contract","Contract"],["Monthly","Monthly $"],["Total","Total $"],["Churn","Churn"]];
let ANALYTICS_DATA=[],ANALYTICS_LOADING=false;
function filtered(){const q=$("#aSearch").value.toLowerCase(),f={Gender:$("#aGender").value,Contract:$("#aContract").value,Internet:$("#aInternet").value,Churn:$("#aChurn").value};
 return ANALYTICS_DATA.filter(c=>String(c.id).toLowerCase().includes(q)&&Object.keys(f).every(k=>!f[k]||c[k]===f[k])).sort((a,b)=>{
  const av=a[A.sort],bv=b[A.sort];
  const numeric=typeof av==="number"&&typeof bv==="number";
  return (numeric?av-bv:String(av).localeCompare(String(bv)))*A.dir
 })}
function renderA(){const d=filtered(),pages=Math.max(1,Math.ceil(d.length/A.per));A.page=Math.min(A.page,pages);const rows=d.slice((A.page-1)*A.per,A.page*A.per);
 $("#aCount").textContent=`${d.length} matching records.`;$("#pinfo").textContent=`Page ${A.page} of ${pages}`;$("#prev").disabled=A.page<=1;$("#next").disabled=A.page>=pages;
 $("#aTable").innerHTML=`<thead><tr>${COLS.map(c=>`<th data-k="${c[0]}">${c[1]}${A.sort===c[0]?(A.dir>0?" ▲":" ▼"):""}</th>`).join("")}</tr></thead><tbody>${rows.length?rows.map(r=>`<tr data-id="${r.id}">${COLS.map(c=>`<td>${c[0]==="Churn"?badge(r.Churn==="Yes"?"Churned":"Retained",r.Churn==="Yes"?"b-red":"b-grn"):r[c[0]]}</td>`).join("")}</tr>`).join(""):`<tr><td colspan="11"><div class="empty">No customers match your filters.</div></td></tr>`}</tbody>`;
 $$("#aTable th").forEach(th=>th.onclick=()=>{A.dir=A.sort===th.dataset.k?-A.dir:1;A.sort=th.dataset.k;renderA()});
 $$("#aTable tbody tr[data-id]").forEach(tr=>tr.onclick=()=>{const c=ANALYTICS_DATA.find(x=>x.id===tr.dataset.id);$("#mBody").innerHTML=`<h3>Customer ${c.id}</h3><p class="muted">${API.cfg().mode==="live"?"Actual CSV record":"Demo record"}</p><table>${COLS.map(k=>`<tr><td><b>${k[1]}</b></td><td>${c[k[0]]}</td></tr>`).join("")}</table>`;$("#modal").classList.add("open")})}
async function loadAnalytics(){
 if(ANALYTICS_LOADING)return;
 ANALYTICS_LOADING=true;$("#aCount").textContent="Loading customer records...";
 try{
  const data=await API.getAnalytics();
  if(!Array.isArray(data)||data.length===0)throw new Error("The customer analytics response is empty.");
  ANALYTICS_DATA=data;$("#aTotal").textContent=data.length.toLocaleString();A.page=1;renderA();
 }catch(e){$("#aCount").textContent="Unable to load customer records.";$("#aTable").innerHTML=`<tbody><tr><td colspan="11"><div class="empty">${escapeHTML(e.message)}</div></td></tr></tbody>`;}
 finally{ANALYTICS_LOADING=false}
}
INIT.analytics=()=>{if(INIT.analytics.done)return renderA();INIT.analytics.done=1;
 ["#aSearch","#aGender","#aContract","#aInternet","#aChurn"].forEach(s=>$(s).addEventListener("input",()=>{A.page=1;renderA()}));
 $("#aReset").onclick=()=>{["#aSearch","#aGender","#aContract","#aInternet","#aChurn"].forEach(s=>$(s).value="");A.page=1;renderA()};
 $("#prev").onclick=()=>{A.page--;renderA()};$("#next").onclick=()=>{A.page++;renderA()};
 $("#aTotal").textContent="—";loadAnalytics()};

// Customer Segmentation (real K-Means results from the IBM Telco dataset)
let SEGMENT_DATA=null,SEGMENT_LOADING=false;

function setSegmentLoading(){
 $("#segmentKpis").innerHTML=[["Loading","Calculating clusters"],["Loading","Current result"],["Loading","K-Means assignment"],["Loading","Dataset summary"]].map(x=>`<div class="kpi segment-kpi"><div class="ic"><i class="fa-solid fa-spinner fa-spin"></i></div><div class="segment-kpi-copy"><small>${x[0]}</small><b>${x[1]}</b></div></div>`).join("");
 $("#sTable").innerHTML=`<tbody><tr><td><div class="empty">Loading cluster assignments...</div></td></tr></tbody>`;
}

function renderSegments(){
 if(!SEGMENT_DATA)return;
 const clusters=SEGMENT_DATA.clusters;
 const selected=$("#sBy").value;
 const visible=selected==="all"?clusters:clusters.filter(c=>String(c.cluster)===selected);
 if(!visible.length){
  $("#segmentKpis").innerHTML=`<div class="empty">No cluster assignments are available for this selection.</div>`;
  $("#sTable").innerHTML="";
  return;
 }

 const largest=clusters.reduce((a,b)=>b.size>a.size?b:a,clusters[0]);
 const highestChurn=clusters.reduce((a,b)=>b.churnRate>a.churnRate?b:a,clusters[0]);
 const overview=[
  {label:"Total customers",value:SEGMENT_DATA.totalCustomers.toLocaleString(),detail:"Actual IBM Telco records",icon:"fa-users",color:"#16B8C4"},
  {label:"K-Means clusters",value:String(SEGMENT_DATA.nClusters),detail:"StandardScaler + OneHotEncoder",icon:"fa-layer-group",color:"#64748B"},
  {label:"Largest cluster",value:largest.label,detail:`${largest.size.toLocaleString()} customers · ${largest.share.toFixed(1)}%`,icon:"fa-people-group",color:"#3F827C"},
  {label:"Highest churn cluster",value:highestChurn.label,detail:`${highestChurn.churnRate.toFixed(2)}% · ${highestChurn.churnCount} customers`,icon:"fa-arrow-trend-up",color:"#B85C68"}
 ];
 $("#segmentKpis").innerHTML=overview.map(x=>`<div class="kpi segment-kpi"><div class="ic" style="background:${x.color}"><i class="fa-solid ${x.icon}" aria-hidden="true"></i></div><div class="segment-kpi-copy"><small>${x.label}</small><b>${x.value}</b><span>${x.detail}</span></div></div>`).join("");

 const labels=visible.map(c=>c.label);
 mkChart("cSeg",{type:"bar",data:{labels,datasets:[
  {label:"Customers",data:visible.map(c=>c.size),backgroundColor:"#16B8C4",hoverBackgroundColor:"#129EAA",borderRadius:7,maxBarThickness:54},
  {label:"Churned customers",data:visible.map(c=>c.churnCount),backgroundColor:"#B85C68",hoverBackgroundColor:"#A84D59",borderRadius:7,maxBarThickness:54}
 ]},options:{
  interaction:{mode:"index",intersect:false},
  plugins:{legend:{position:"bottom",labels:{usePointStyle:true,padding:16,color:"#64748B"}},tooltip:{backgroundColor:"#101A2D",titleFont:{size:11},bodyFont:{size:11},padding:9,cornerRadius:6}},
  scales:{x:{grid:{display:false},ticks:{color:"#64748B"}},y:{beginAtZero:true,ticks:{precision:0,color:"#64748B"},grid:{color:"rgba(226,232,240,.72)"}}}
 }});

 const colors=["#16B8C4","#64748B","#3F827C","#B85C68"];
 $("#sTable").innerHTML=`<thead><tr><th>Cluster</th><th>Customers</th><th>Share</th><th>Churned</th><th>Churn rate</th><th>Avg tenure</th><th>Avg monthly</th><th>Avg total</th></tr></thead><tbody>${visible.map((c,i)=>`<tr><td><span class="segment-name"><i style="--segment-color:${colors[i%colors.length]}"></i>${escapeHTML(c.label)}</span></td><td>${c.size.toLocaleString()}</td><td>${c.share.toFixed(2)}%</td><td>${c.churnCount.toLocaleString()}</td><td>${c.churnRate.toFixed(2)}%</td><td>${c.averageTenure.toFixed(1)} mo</td><td>$${c.averageMonthlyCharges.toFixed(2)}</td><td>$${c.averageTotalCharges.toFixed(2)}</td></tr>`).join("")}</tbody>`;
}

async function loadSegments(){
 if(SEGMENT_LOADING)return;
 SEGMENT_LOADING=true;
 setSegmentLoading();
 try{
  const data=await API.call("/api/segments/clusters");
  if(!data||!Array.isArray(data.clusters)||data.clusters.length===0){
   throw new Error("The segmentation response contains no clusters.");
  }
  SEGMENT_DATA=data;
  const select=$("#sBy");
  select.innerHTML=`<option value="all">All clusters</option>${data.clusters.map(c=>`<option value="${c.cluster}">${escapeHTML(c.label)}</option>`).join("")}`;
  select.value="all";
  renderSegments();
 }catch(e){
  $("#segmentKpis").innerHTML="";
  $("#sTable").innerHTML=`<tbody><tr><td><div class="empty">${escapeHTML(e.message)}</div></td></tr></tbody>`;
 }finally{
  SEGMENT_LOADING=false;
 }
}

INIT.segments=()=>{if(!INIT.segments.done){INIT.segments.done=1;$("#sBy").onchange=renderSegments}
 if(!SEGMENT_DATA)loadSegments();else renderSegments()
};
