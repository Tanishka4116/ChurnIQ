INIT.regression=()=>{if(INIT.regression.done)return;INIT.regression.done=1;
 const groups=[
  {title:"Customer information",keys:["gender","senior","partner","dependents","tenure"]},
  {title:"Service information",keys:["phone","lines","internet","security","backup","protection","support","tv","movies"]},
  {title:"Subscription information",keys:["contract","paperless","payment"]}
 ];
 $("#regForm").innerHTML=groups.map((g,i)=>`<fieldset class="regression-fieldset"><legend>${g.title}</legend><div class="form regression-fields" id="regFields${i}"></div></fieldset>`).join("");
 groups.forEach((g,i)=>buildForm(`#regFields${i}`,FIELDS.filter(f=>g.keys.includes(f.k))));
 $("#regBtn").onclick=async()=>{const d=readForm("#regForm",FIELDS);if(!d)return;const b=$("#regBtn"),idleContent=b.innerHTML;b.disabled=true;b.setAttribute("aria-busy","true");b.classList.add("is-loading");b.innerHTML='<i class="fa-solid fa-spinner fa-spin" aria-hidden="true"></i> Estimating…';$("#regOut").innerHTML='<div class="spinner" role="status" aria-label="Estimating monthly charges"></div>';
  try{const r=await API.predictCharges(d);
   $("#regOut").innerHTML=`<div class="result regression-result">${r.mock?'<div class="warn"><b>DEMO RESULT</b> – simple rule-based estimate, not the trained Linear Regression model.</div>':""}
   <div class="regression-result-summary"><h4>Predicted monthly charges</h4><div class="big">$${(+r.amount).toFixed(2)}</div><p class="muted">${escapeHTML(r.currency)}</p>
   <p class="regression-result-explainer">${r.mock?"Illustrative estimate based on the submitted customer and service details.":"Estimate returned by the configured prediction backend."}</p></div>
   ${r.breakdown?'<div class="ch regression-breakdown-chart"><canvas id="cReg"></canvas></div>':'<p class="muted regression-breakdown-unavailable">Charge breakdown unavailable: the live model does not provide component values.</p>'}<h4>Input summary</h4><ul>${["contract","internet","tenure","gender"].map(k=>`<li>${k}: ${d[k]}</li>`).join("")}</ul></div>`;
   if(r.breakdown)mkChart("cReg",{type:"bar",data:{labels:Object.keys(r.breakdown),datasets:[{label:"Demo component ($)",data:Object.values(r.breakdown),backgroundColor:"#7c3aed",borderRadius:6}]},options:{plugins:{legend:{display:false}}}});
   toast("Prediction complete")}catch(e){$("#regOut").innerHTML=`<div class="empty"><i class="fa-solid fa-triangle-exclamation"></i>${e.message}</div>`;toast("Prediction failed","err")}
  finally{b.disabled=false;b.removeAttribute("aria-busy");b.classList.remove("is-loading");b.innerHTML=idleContent}};
};
