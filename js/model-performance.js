const MET=["Accuracy","Precision","Recall","F1"];
const MCOL=["#16B8C4","#64748B","#3F827C","#B85C68"];
const CLASSIFIER_ORDER=["Logistic Regression","Decision Tree","Random Forest"];

function drawModels(){
 const m=$("#mMetric").value,ms=m==="all"?MET:[m];
 mkChart("cModels",{type:"bar",data:{labels:CLS.map(c=>c.name),datasets:ms.map(k=>({
  label:k==="F1"?"F1 Score":k,
  data:CLS.map(c=>c[k]),
  backgroundColor:MCOL[MET.indexOf(k)],
  borderRadius:7,
  maxBarThickness:64
 }))},options:{
  interaction:{mode:"index",intersect:false},
  plugins:{legend:{position:"bottom",labels:{usePointStyle:true,padding:18}},tooltip:{callbacks:{label:ctx=>`${ctx.dataset.label}: ${ctx.parsed.y.toFixed(2)}%`}}},
  scales:{x:{grid:{display:false}},y:{min:0,max:100,grid:{color:"rgba(148,163,184,.18)"},ticks:{callback:value=>`${value}%`}}}
 }});
}

function setModelLoading(){
 $("#regMetrics").innerHTML=[["MAE"],["MSE"],["RMSE"],["R²"]].map(x=>`<div class="kpi"><div class="ic"><i class="fa-solid fa-spinner fa-spin"></i></div><div><small>${x[0]}</small><b>Loading</b></div></div>`).join("");
 $("#mDesc").innerHTML=`<article class="card mcard model-score-card"><div class="empty">Loading saved classification metrics...</div></article>`;
 $("#mTable").innerHTML=`<thead><tr><th>Model</th>${MET.map(k=>`<th>${k==="F1"?"F1 Score":k}</th>`).join("")}</tr></thead><tbody><tr><td colspan="5"><div class="empty">Loading model performance...</div></td></tr></tbody>`;
 $("#best").innerHTML=`<p class="empty">Loading model metrics...</p>`;
}

function setModelError(message){
 const error=escapeHTML(message);
 $("#regMetrics").innerHTML="";
 $("#mDesc").innerHTML="";
 $("#mTable").innerHTML=`<thead><tr><th>Model</th>${MET.map(k=>`<th>${k==="F1"?"F1 Score":k}</th>`).join("")}</tr></thead><tbody><tr><td colspan="5"><div class="empty">${error}</div></td></tr></tbody>`;
 $("#best").innerHTML=`<p class="empty">${error}</p>`;
 if(charts.cModels)charts.cModels.destroy();
}

function normalizePercentage(value){
 const number=Number(value);
 if(!Number.isFinite(number))throw new Error("A saved classification metric is not numeric.");
 return Number((number<=1?number*100:number).toFixed(2));
}

function normalizeRegression(performance){
 const required=["MAE","MSE","RMSE","R2"];
 for(const key of required){
  if(performance[key]===undefined||performance[key]===null||!Number.isFinite(Number(performance[key]))){
   throw new Error(`Saved regression metric ${key} is missing or invalid.`);
  }
 }
 return {
  MAE:Number(performance.MAE),
  MSE:Number(performance.MSE),
  RMSE:Number(performance.RMSE),
  R2:Number(performance.R2)
 };
}

function renderModelPerformance(performance){
 if(!performance||!performance.classification||!performance.regression){
  throw new Error("The model-performance response is empty.");
 }

 REG=normalizeRegression(performance.regression);
 CLS=CLASSIFIER_ORDER.map(name=>{
  const metrics=performance.classification[name];
  if(!metrics)throw new Error(`Saved metrics for ${name} are missing.`);
  if(!["Accuracy","Precision","Recall","F1 Score"].every(key=>metrics[key]!==undefined)){
   throw new Error(`Saved classification metrics for ${name} are incomplete.`);
  }
  return {
   name,
   Accuracy:normalizePercentage(metrics.Accuracy),
   Precision:normalizePercentage(metrics.Precision),
   Recall:normalizePercentage(metrics.Recall),
   F1:normalizePercentage(metrics["F1 Score"]),
   desc:name==="Logistic Regression"?"Linear model estimating churn probability."
    :name==="Decision Tree"?"Rule-based classifier using feature splits."
    :"Ensemble classifier using multiple decision trees."
  };
 });

 $("#regMetrics").innerHTML=[
  ["MAE",REG.MAE],["MSE",REG.MSE],["RMSE",REG.RMSE],["R²",REG.R2]
 ].map((x,i)=>`<div class="kpi"><div class="ic" style="background:${MCOL[i]}"><i class="fa-solid fa-ruler"></i></div><div><small>${x[0]}</small><b>${x[1].toFixed(4)}</b></div></div>`).join("");

 $("#mTable").innerHTML=`<thead><tr><th>Model</th>${MET.map(k=>`<th>${k==="F1"?"F1 Score":k}</th>`).join("")}</tr></thead><tbody>${CLS.map(c=>`<tr><td><b>${escapeHTML(c.name)}</b></td>${MET.map(k=>`<td>${c[k].toFixed(2)}%</td>`).join("")}</tr>`).join("")}</tbody>`;

 const leader=metric=>CLS.reduce((best,c)=>c[metric]>best[metric]?c:best,CLS[0]);
 const bestF1=leader("F1"),bestPrecision=leader("Precision"),bestRecall=leader("Recall");
 $("#best").innerHTML=`<div class="model-insight-list">
 <p class="model-insight"><span class="model-insight-icon insight-f1"><i class="fa-solid fa-award" aria-hidden="true"></i></span><span><b>${escapeHTML(bestF1.name)}</b> has the highest F1 score at <b>${bestF1.F1.toFixed(2)}%</b>.</span></p>
 <p class="model-insight"><span class="model-insight-icon insight-precision"><i class="fa-solid fa-bullseye" aria-hidden="true"></i></span><span><b>${escapeHTML(bestPrecision.name)}</b> has the highest precision at <b>${bestPrecision.Precision.toFixed(2)}%</b>.</span></p>
 <p class="model-insight"><span class="model-insight-icon insight-recall"><i class="fa-solid fa-magnifying-glass-chart" aria-hidden="true"></i></span><span><b>${escapeHTML(bestRecall.name)}</b> has the highest recall at <b>${bestRecall.Recall.toFixed(2)}%</b>.</span></p>
 <div class="model-metric-explainer"><b>Why these measures matter</b><p>Precision shows how often customers flagged as likely to churn actually churn; recall shows how many actual churners are identified; F1 balances precision and recall.</p></div></div>`;

 $("#mDesc").innerHTML=CLS.map(c=>`<article class="card mcard model-score-card ${c===bestF1?"best":""}">
 <div class="model-score-heading"><div><h4>${escapeHTML(c.name)}</h4><p>${escapeHTML(c.desc)}</p></div>${c===bestF1?badge("Top F1 score","b-grn"):""}</div>
 <div class="model-score-metrics">${MET.map(k=>`<div class="model-score-metric"><span>${k==="F1"?"F1 Score":k}</span><b>${c[k].toFixed(2)}%</b></div>`).join("")}</div>
 </article>`).join("");
 drawModels();
}

async function loadCrossValidation(){
 const loading=$("#cvLoading"),error=$("#cvError"),content=$("#cvContent");
 loading.hidden=false;error.hidden=true;content.hidden=true;
 try{
  const results=await API.call("/api/cross-validation");
  const models=results?.models;
  if(!models)throw new Error("Cross-validation results are missing.");

  const classifierNames=["Logistic Regression","Decision Tree","Random Forest"];
  const classifiers=classifierNames.map(name=>{
   const model=models[name];
   if(!model)throw new Error(`Cross-validation results for ${name} are missing.`);
   return {
    name,
    accuracy:model.metrics.accuracy,
    precision:model.metrics.precision,
    recall:model.metrics.recall,
    f1:model.metrics.f1
   };
  });
  const regression=models["Linear Regression"];
  if(!regression)throw new Error("Cross-validation results for Linear Regression are missing.");

  mkChart("cvChart",{type:"bar",data:{labels:classifiers.map(c=>c.name),datasets:[
   {label:"Mean Accuracy",data:classifiers.map(c=>c.accuracy.mean*100),backgroundColor:"#16B8C4",hoverBackgroundColor:"#129EAA",borderRadius:7,maxBarThickness:64},
   {label:"Mean F1 Score",data:classifiers.map(c=>c.f1.mean*100),backgroundColor:"#64748B",hoverBackgroundColor:"#475569",borderRadius:7,maxBarThickness:64}
  ]},options:{
   interaction:{mode:"index",intersect:false},
   plugins:{legend:{position:"bottom",labels:{usePointStyle:true,padding:16,color:"#64748B"}},tooltip:{backgroundColor:"#101A2D",callbacks:{label:ctx=>`${ctx.dataset.label}: ${ctx.parsed.y.toFixed(2)}%`}}},
   scales:{x:{grid:{display:false},ticks:{color:"#64748B"}},y:{beginAtZero:true,max:100,grid:{color:"rgba(226,232,240,.72)"},ticks:{callback:value=>`${value}%`,color:"#64748B"}}}
  }});

  $("#cvTable").innerHTML=`<thead><tr><th>Model</th><th>Mean Accuracy / MAE</th><th>Precision</th><th>Recall</th><th>F1 Score</th><th>RMSE</th><th>R²</th><th>Standard Deviation</th></tr></thead><tbody>
  ${classifiers.map(c=>`<tr><td><b>${escapeHTML(c.name)}</b></td><td>${(c.accuracy.mean*100).toFixed(2)}%</td><td>${(c.precision.mean*100).toFixed(2)}%</td><td>${(c.recall.mean*100).toFixed(2)}%</td><td>${(c.f1.mean*100).toFixed(2)}%</td><td>—</td><td>—</td><td>Accuracy ± ${(c.accuracy.std*100).toFixed(2)}%; Precision ± ${(c.precision.std*100).toFixed(2)}%; Recall ± ${(c.recall.std*100).toFixed(2)}%; F1 ± ${(c.f1.std*100).toFixed(2)}%</td></tr>`).join("")}
  <tr><td><b>Linear Regression</b></td><td>${regression.metrics.mae.mean.toFixed(4)} MAE</td><td>—</td><td>—</td><td>—</td><td>${regression.metrics.rmse.mean.toFixed(4)}</td><td>${regression.metrics.r2.mean.toFixed(4)}</td><td>MAE ± ${regression.metrics.mae.std.toFixed(4)}; MSE ± ${regression.metrics.mse.std.toFixed(4)}; RMSE ± ${regression.metrics.rmse.std.toFixed(4)}; R² ± ${regression.metrics.r2.std.toFixed(6)}</td></tr>
  </tbody>`;
  loading.hidden=true;content.hidden=false;
 }catch(e){
  loading.hidden=true;error.hidden=false;error.textContent=e.message||"Unable to load cross-validation results.";
 }
}

INIT.models=async()=>{
 if(!INIT.models.done){
  INIT.models.done=1;
  $("#mMetric").onchange=drawModels;
 }
 setModelLoading();
 try{
  const performance=await API.call("/models/performance");
  renderModelPerformance(performance);
 }catch(e){
  setModelError(e.message||"Unable to load model performance.");
 }
 loadCrossValidation();
};
