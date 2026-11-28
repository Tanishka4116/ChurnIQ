let REPORT_DATA=null;

function reportLoading(){
 $("#reportSummary").innerHTML=[["Loading","Loading"],["Loading","Loading"],["Loading","Loading"],["Loading","Loading"]].map(x=>`<div class="kpi report-summary-kpi"><div class="ic"><i class="fa-solid fa-spinner fa-spin"></i></div><div><small>${x[0]}</small><b>${x[1]}</b></div></div>`).join("");
 $("#reportBody").innerHTML=`<article class="report-preview"><div class="empty">Loading actual dataset and model performance data...</div></article>`;
 $("#printBtn").disabled=true;$("#jsonBtn").disabled=true;$("#csvBtn").disabled=true;
}

function reportError(message){
 $("#reportSummary").innerHTML="";
 $("#reportBody").innerHTML=`<article class="report-preview"><div class="empty">${escapeHTML(message)}</div></article>`;
 $("#printBtn").disabled=true;$("#jsonBtn").disabled=true;$("#csvBtn").disabled=true;
}

function normalizePercentage(value){
 const number=Number(value);
 if(!Number.isFinite(number))throw new Error("A model percentage metric is invalid.");
 return Number((number<=1?number*100:number).toFixed(2));
}

function csvCell(value){
 const text=String(value??"");
 return /[",\n]/.test(text)?'"'+text.replace(/"/g,'""')+'"':text;
}

async function loadReport(){
 reportLoading();
 try{
  const [dataset,performance,analytics,segmentation]=await Promise.all([
   API.call("/api/dashboard/summary"),
   API.call("/models/performance"),
   API.call("/analytics/customers"),
   API.call("/api/segments/clusters")
  ]);
  if(!dataset||dataset.total!==7043||!performance?.classification||!performance?.regression){
   throw new Error("The report API returned incomplete dataset or model data.");
  }
  if(!Array.isArray(analytics)||analytics.length===0){
   throw new Error("Customer analytics data is empty.");
  }
  if(!segmentation||!Array.isArray(segmentation.clusters)){
   throw new Error("Customer segmentation data is unavailable.");
  }

  REPORT_DATA={dataset,performance,analytics,segmentation,generatedAt:new Date()};
  renderReport();
 }catch(e){
  reportError(e.message||"Unable to generate the report.");
 }
}

function renderReport(){
 const {dataset,performance,analytics,segmentation,generatedAt}=REPORT_DATA;
 const formatCount=new Intl.NumberFormat("en-US");
 const generated=new Intl.DateTimeFormat("en-US",{dateStyle:"medium",timeStyle:"short"}).format(generatedAt);
 const classifiers=["Logistic Regression","Decision Tree","Random Forest"].map(name=>{
  const metrics=performance.classification[name];
  if(!metrics)throw new Error(`Metrics for ${name} are unavailable.`);
  return {
   name,
   Accuracy:normalizePercentage(metrics.Accuracy),
   Precision:normalizePercentage(metrics.Precision),
   Recall:normalizePercentage(metrics.Recall),
   F1:normalizePercentage(metrics["F1 Score"])
  };
 });
 const regression={
  MAE:Number(performance.regression.MAE),
  MSE:Number(performance.regression.MSE),
  RMSE:Number(performance.regression.RMSE),
  R2:Number(performance.regression.R2)
 };
 if(Object.values(regression).some(value=>!Number.isFinite(value))){
  throw new Error("The saved regression metrics are invalid.");
 }
 const best=classifiers.reduce((leader,current)=>current.F1>leader.F1?current:leader,classifiers[0]);

 const summaries=[
  {label:"Total customers",value:formatCount.format(dataset.total),icon:"fa-users",color:"#16B8C4"},
  {label:"Churned customers",value:formatCount.format(dataset.churned),icon:"fa-user-minus",color:"#B85C68"},
  {label:"Retained customers",value:formatCount.format(dataset.retained),icon:"fa-user-check",color:"#3F827C"},
  {label:"Churn rate",value:dataset.churnRate.toFixed(2)+"%",icon:"fa-percent",color:"#64748B"}
 ];
 $("#reportSummary").innerHTML=summaries.map(x=>`<div class="kpi report-summary-kpi"><div class="ic" style="background:${x.color}"><i class="fa-solid ${x.icon}" aria-hidden="true"></i></div><div><small>${x.label}</small><b>${x.value}</b></div></div>`).join("");

 const contractRows=Object.entries(dataset.contract).map(([name,count])=>`
  <tr><td>${escapeHTML(name)}</td><td>${formatCount.format(count)}</td></tr>`).join("");
 const internetRows=Object.entries(dataset.internet).map(([name,values])=>`
  <tr><td>${escapeHTML(name)}</td><td>${formatCount.format(values.total)}</td><td>${formatCount.format(values.churn)}</td><td>${(values.churn/values.total*100).toFixed(2)}%</td></tr>`).join("");
 const clusterRows=segmentation.clusters.map(cluster=>`
  <tr><td>${escapeHTML(cluster.label)}</td><td>${formatCount.format(cluster.size)}</td><td>${cluster.share.toFixed(2)}%</td><td>${formatCount.format(cluster.churnCount)}</td><td>${cluster.churnRate.toFixed(2)}%</td><td>${cluster.averageTenure.toFixed(1)} mo</td><td>$${cluster.averageMonthlyCharges.toFixed(2)}</td></tr>`).join("");

 $("#reportBody").innerHTML=`<article class="report-preview">
  <header class="report-preview-header"><div><span class="tag report-preview-tag">COMBINED REPORT</span>
   <h2>Churn Analytics Report</h2><p>Actual IBM Telco dataset summary and saved model evaluation results.</p></div>
   <div class="report-generated"><span>Generated</span><time>${escapeHTML(generated)}</time></div>
  </header>
  <section class="report-section"><div class="report-section-heading"><span class="report-section-number">01</span>
   <div><h3>Customer analytics report</h3><p>Dataset totals and churn summary from ${formatCount.format(dataset.total)} records.</p></div></div>
   <div class="tablewrap report-table-wrap"><table class="report-table report-summary-table"><thead><tr><th>Measure</th><th>Value</th></tr></thead><tbody>
    <tr><td>Total customers</td><td>${formatCount.format(dataset.total)}</td></tr>
    <tr><td>Churned customers</td><td>${formatCount.format(dataset.churned)}</td></tr>
    <tr><td>Retained customers</td><td>${formatCount.format(dataset.retained)}</td></tr>
    <tr><td>Churn rate</td><td>${dataset.churnRate.toFixed(2)}%</td></tr>
   </tbody></table></div>
   <div class="tablewrap report-table-wrap"><table class="report-table"><thead><tr><th>Contract</th><th>Customers</th></tr></thead><tbody>${contractRows}</tbody></table></div>
   <div class="tablewrap report-table-wrap"><table class="report-table"><thead><tr><th>Internet service</th><th>Customers</th><th>Churned</th><th>Churn rate</th></tr></thead><tbody>${internetRows}</tbody></table></div>
  </section>
  <section class="report-section"><div class="report-section-heading"><span class="report-section-number report-violet">02</span>
   <div><h3>Monthly charges regression metrics</h3><p>Linear Regression evaluation saved with the model bundle.</p></div></div>
   <div class="tablewrap report-table-wrap"><table class="report-table report-regression-table"><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>
    <tr><td>MAE</td><td>${regression.MAE.toFixed(4)}</td></tr><tr><td>MSE</td><td>${regression.MSE.toFixed(4)}</td></tr>
    <tr><td>RMSE</td><td>${regression.RMSE.toFixed(4)}</td></tr><tr><td>R²</td><td>${regression.R2.toFixed(4)}</td></tr>
   </tbody></table></div>
  </section>
  <section class="report-section"><div class="report-section-heading"><span class="report-section-number report-cyan">03</span>
   <div><h3>Churn model performance</h3><p>Saved classification metrics for the three churn models.</p></div></div>
   <div class="tablewrap report-table-wrap"><table class="report-table report-classification-table"><thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1 Score</th></tr></thead>
    <tbody>${classifiers.map(c=>`<tr><td>${escapeHTML(c.name)}</td><td>${c.Accuracy.toFixed(2)}%</td><td>${c.Precision.toFixed(2)}%</td><td>${c.Recall.toFixed(2)}%</td><td>${c.F1.toFixed(2)}%</td></tr>`).join("")}</tbody>
   </table></div>
   <div class="report-best-model"><i class="fa-solid fa-award" aria-hidden="true"></i><p><b>Highest F1 score:</b> ${escapeHTML(best.name)} (${best.F1.toFixed(2)}%). Confusion matrix values were not provided.</p></div>
  </section>
  <section class="report-section"><div class="report-section-heading"><span class="report-section-number">04</span>
   <div><h3>Customer segmentation report</h3><p>${escapeHTML(segmentation.algorithm)} assignments using ${segmentation.nClusters} clusters across ${formatCount.format(segmentation.totalCustomers)} customers.</p></div></div>
   <div class="tablewrap report-table-wrap"><table class="report-table"><thead><tr><th>Cluster</th><th>Customers</th><th>Share</th><th>Churned</th><th>Churn rate</th><th>Avg tenure</th><th>Avg monthly</th></tr></thead><tbody>${clusterRows}</tbody></table></div>
  </section>
 </article>`;

 $("#printBtn").disabled=false;$("#jsonBtn").disabled=false;$("#csvBtn").disabled=false;
}

$("#printBtn").onclick=()=>window.print();
$("#jsonBtn").onclick=()=>{
 if(!REPORT_DATA){toast("Report data is not ready","err");return;}
 const data={
  generatedAt:REPORT_DATA.generatedAt.toISOString(),
  dataset:REPORT_DATA.dataset,
  regression:REPORT_DATA.performance.regression,
  classification:REPORT_DATA.performance.classification,
  segmentation:REPORT_DATA.segmentation,
  customerAnalyticsRecordCount:REPORT_DATA.analytics.length
 };
 download("churniq-report.json",JSON.stringify(data,null,2),"application/json");
 toast("JSON exported");
};
$("#csvBtn").onclick=()=>{
 if(!REPORT_DATA){toast("Report data is not ready","err");return;}
 const rows=[
  ["Section","Name","Metric","Value"],
  ...Object.entries(REPORT_DATA.dataset.contract).map(([name,count])=>["Dataset","Contract",name,count]),
  ...Object.entries(REPORT_DATA.dataset.internet).map(([name,values])=>["Dataset","Internet Service",name,`${values.total} customers; ${values.churn} churned; ${(values.churn/values.total*100).toFixed(2)}% churn`]),
  ...Object.entries(REPORT_DATA.performance.regression).map(([name,value])=>["Regression",name,name,value]),
  ...Object.entries(REPORT_DATA.performance.classification).flatMap(([name,metrics])=>METRICS_CSV(name,metrics))
 ];
 download("churniq-report.csv",rows.map(row=>row.map(csvCell).join(",")).join("\n"),"text/csv");
 toast("CSV exported");
};

function METRICS_CSV(name,metrics){
 return [
  ["Classification",name,"Accuracy",normalizePercentage(metrics.Accuracy)],
  ["Classification",name,"Precision",normalizePercentage(metrics.Precision)],
  ["Classification",name,"Recall",normalizePercentage(metrics.Recall)],
  ["Classification",name,"F1 Score",normalizePercentage(metrics["F1 Score"])]
 ];
}

INIT.reports=()=>{loadReport()};
