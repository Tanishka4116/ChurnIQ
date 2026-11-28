INIT.dashboard=async()=>{
 const k=[["Total Customers",REAL.total.toLocaleString(),"fa-users","#3b82f6"],["Churned Customers",REAL.churned.toLocaleString(),"fa-user-minus","#ef4444"],["Retained Customers",REAL.retained.toLocaleString(),"fa-user-check","#10b981"],["Churn Rate",REAL.rate+"%","fa-percent","#7c3aed"]];
 $("#kpis").innerHTML=k.map(x=>`<div class="kpi"><div class="ic" style="background:${x[3]}"><i class="fa-solid ${x[2]}"></i></div><div><small>${x[0]}</small><b>${x[1]}</b></div></div>`).join("");
 let summary;
 try{
  summary=await API.call("/api/dashboard/summary");
 }catch(e){
  ["cDonut","cContract","cInternet","cCharges"].forEach(id=>{
   const canvas=document.getElementById(id);
   if(canvas)canvas.parentElement.innerHTML=`<div class="empty">${escapeHTML(e.message)}</div>`;
  });
  $("#insights").innerHTML=`<li>${escapeHTML(e.message)}</li>`;
  return;
 }

 mkChart("cDonut",{type:"doughnut",data:{labels:["Retained","Churned"],datasets:[{data:[summary.retained,summary.churned],backgroundColor:["#16B8C4","#B85C68"],borderWidth:0,hoverOffset:3}]},options:{cutout:"68%",plugins:{legend:{position:"bottom",labels:{boxWidth:8,boxHeight:8,usePointStyle:true,padding:14,font:{family:"Inter, Segoe UI, system-ui",size:11},color:"#64748B"}},tooltip:{backgroundColor:"#101A2D",titleFont:{size:11},bodyFont:{size:11},padding:9,cornerRadius:6,displayColors:true}}}});
 mkChart("cContract",{
  type:"bar",
  data:{labels:Object.keys(summary.contract),datasets:[{label:"Customers",data:Object.values(summary.contract),backgroundColor:"#16B8C4",hoverBackgroundColor:"#129EAA",borderRadius:5,borderSkipped:false,maxBarThickness:42}]},
  options:{plugins:{legend:{display:false},tooltip:{backgroundColor:"#101A2D",titleFont:{size:11},bodyFont:{size:11},padding:9,cornerRadius:6}},scales:{x:{grid:{display:false},border:{display:false},ticks:{font:{size:10},color:"#64748B"}},y:{beginAtZero:true,grid:{color:"rgba(226,232,240,.72)"},border:{display:false},ticks:{precision:0,font:{size:10},color:"#64748B"}}}}
 });
 const ik=Object.keys(summary.internet);
 mkChart("cInternet",{
  type:"bar",
  data:{labels:ik,datasets:[
   {label:"Retained",data:ik.map(i=>summary.internet[i].total-summary.internet[i].churn),backgroundColor:"#16B8C4",hoverBackgroundColor:"#129EAA",borderRadius:4,borderSkipped:false},
   {label:"Churned",data:ik.map(i=>summary.internet[i].churn),backgroundColor:"#B85C68",hoverBackgroundColor:"#A84D59",borderRadius:4,borderSkipped:false}
  ]},
  options:{plugins:{legend:{position:"bottom",labels:{boxWidth:8,boxHeight:8,usePointStyle:true,padding:12,font:{size:11},color:"#64748B"}},tooltip:{backgroundColor:"#101A2D",titleFont:{size:11},bodyFont:{size:11},padding:9,cornerRadius:6}},scales:{x:{stacked:true,grid:{display:false},border:{display:false},ticks:{font:{size:10},color:"#64748B"}},y:{beginAtZero:true,stacked:true,grid:{color:"rgba(226,232,240,.72)"},border:{display:false},ticks:{precision:0,font:{size:10},color:"#64748B"}}}}
 });
 mkChart("cCharges",{
  type:"bar",
  data:{labels:summary.monthlyCharges.labels,datasets:[{label:"Customers",data:summary.monthlyCharges.counts,backgroundColor:"#16B8C4",hoverBackgroundColor:"#129EAA",borderRadius:5,borderSkipped:false,maxBarThickness:42}]},
  options:{plugins:{legend:{display:false},tooltip:{backgroundColor:"#101A2D",titleFont:{size:11},bodyFont:{size:11},padding:9,cornerRadius:6}},scales:{x:{grid:{display:false},border:{display:false},ticks:{font:{size:10},color:"#64748B"}},y:{beginAtZero:true,grid:{color:"rgba(226,232,240,.72)"},border:{display:false},ticks:{precision:0,font:{size:10},color:"#64748B"}}}}
 });
 $("#insights").innerHTML=[`Overall churn rate is ${summary.churnRate.toFixed(2)}% (${summary.churned.toLocaleString()} of ${summary.total.toLocaleString()} customers).`,
 `In the IBM Telco dataset, month-to-month contracts account for ${summary.contract["Month-to-month"].toLocaleString()} customers.`,
 `Fiber optic customers account for ${summary.internet["Fiber optic"].churn.toLocaleString()} churned customers, the highest count among internet types.`,
 "Logistic Regression is the best classifier in our experiments (F1 58.82%, Recall 54.81%).","Retention efforts should target short-tenure, month-to-month customers (hypothesis to validate with the model)."].map(t=>`<li>${t}</li>`).join("")};
