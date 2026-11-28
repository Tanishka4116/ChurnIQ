INIT.churn=()=>{if(INIT.churn.done)return;INIT.churn.done=1;
 const groups=[
  {title:"Customer information",keys:["gender","senior","partner","dependents","tenure"]},
  {title:"Service information",keys:["phone","lines","internet","security","backup","protection","support","tv","movies"]},
  {title:"Subscription information",keys:["contract","paperless","payment"]}
 ];
 $("#churnForm").innerHTML=groups.map((g,i)=>`<fieldset class="churn-fieldset"><legend>${g.title}</legend><div class="form churn-fields" id="churnFields${i}"></div></fieldset>`).join("");
 groups.forEach((g,i)=>buildForm(`#churnFields${i}`,FIELDS.filter(f=>g.keys.includes(f.k))));
 $("#churnBtn").onclick=async()=>{const d=readForm("#churnForm",FIELDS);if(!d)return;const b=$("#churnBtn"),idleContent=b.innerHTML;b.disabled=true;b.setAttribute("aria-busy","true");b.classList.add("is-loading");b.innerHTML='<i class="fa-solid fa-spinner fa-spin" aria-hidden="true"></i> Predicting…';$("#churnOut").innerHTML='<div class="spinner" role="status" aria-label="Generating prediction"></div>';
  try{const r=await API.predictChurn(d),col=r.risk==="High"?"#ef4444":r.risk==="Medium"?"#f59e0b":"#10b981",bc=r.risk==="High"?"b-red":r.risk==="Medium"?"b-amb":"b-grn",probability=(r.probability*100).toFixed(1);
   $("#churnOut").innerHTML=`<div class="result churn-result">${r.mock?'<div class="warn"><b>DEMO RESULT</b> – rule-based mock, not a real ML prediction. Connect the backend in Settings.</div>':""}
   <div class="churn-result-summary"><div><h4>Predicted churn status</h4><div class="big">${escapeHTML(r.label)}</div></div><div class="churn-risk"><h4>Risk category</h4>${badge(r.risk+" risk",bc)}</div></div>
   <div class="churn-probability"><div class="churn-probability-heading"><h4>Churn probability</h4><strong>${probability}%</strong></div><div class="bar" role="progressbar" aria-label="Churn probability" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${probability}"><i style="width:${probability}%;background:${col}"></i></div></div>
   <div class="churn-result-details"><section><h4>Contributing factors</h4><ul>${r.factors.map(f=>`<li>${escapeHTML(f)}</li>`).join("")}</ul></section><section><h4>Suggested retention actions</h4><ul>${r.actions.map(f=>`<li>${escapeHTML(f)}</li>`).join("")}</ul></section></div></div>`;toast("Prediction complete")}
  catch(e){$("#churnOut").innerHTML=`<div class="empty"><i class="fa-solid fa-triangle-exclamation"></i>${e.message}</div>`;toast("Prediction failed","err")}
  finally{b.disabled=false;b.removeAttribute("aria-busy");b.classList.remove("is-loading");b.innerHTML=idleContent}};
};
