// All backend access lives here. Local development uses the Flask backend in live mode.
const API={
 cfg(){return JSON.parse(localStorage.getItem("apiCfg")||'{"mode":"live","url":"http://127.0.0.1:8001"}')},
 async call(path,body){
  const c=this.cfg();
  const base=(c.url||"http://127.0.0.1:8001").replace(/\/+$/,"");
  let res;
  try{
   res=await fetch(base+path,{method:body?"POST":"GET",headers:{"Content-Type":"application/json"},body:body?JSON.stringify(body):undefined});
  }catch(e){throw new Error("Cannot reach the backend. Verify that Flask is running at "+base+".")}
  let data=null;
  try{data=await res.json()}catch(e){throw new Error("The backend returned a non-JSON response.");}
  if(!res.ok){
   const message=data&&typeof data.error==="string"?data.error:data&&data.message?data.message:"Server error "+res.status;
   const invalid=data&&data.invalid_fields?" ("+Object.keys(data.invalid_fields).join(", ")+" invalid)":"";
   throw new Error(message+invalid);
  }
  if(data==null)throw new Error("The backend returned an empty response.");
  return data
 },
 delay:ms=>new Promise(r=>setTimeout(r,ms)),
 async predictChurn(d){ // live: POST /predict/churn -> {label,probability,risk,factors[],actions[]}
  if(this.cfg().mode==="live")return this.call("/predict/churn",d);await this.delay(700);
  let p=.2;const f=[];const add=(v,t)=>{p+=v;f.push(t)};
  if(d.contract==="Month-to-month")add(.25,"Month-to-month contract");if(d.contract==="Two year")add(-.2,"Two-year contract");
  if(d.internet==="Fiber optic")add(.1,"Fiber optic internet");if(+d.tenure<12)add(.15,"Short tenure (<12 months)");if(+d.tenure>48)add(-.1,"Long tenure (>48 months)");
  if(d.security==="No")add(.05,"No online security");if(d.support==="No")add(.05,"No tech support");if(d.payment==="Electronic check")add(.05,"Electronic check payment");
  p=Math.min(.97,Math.max(.03,p));const risk=p<.33?"Low":p<.6?"Medium":"High";
  return{mock:true,label:p>=.5?"Churn":"No Churn",probability:p,risk,factors:f.length?f:["No strong risk factors"],
   actions:risk==="Low"?["Maintain regular engagement","Offer loyalty rewards"]:["Offer a 1–2 year contract discount","Bundle tech support / security free trial","Proactive retention call","Move to automatic payment"]}},
 async predictCharges(d){ // live: POST /predict/charges -> {amount,currency,breakdown{}}
  if(this.cfg().mode==="live")return this.call("/predict/charges",d);await this.delay(600);
  const b={"Base":20};b["Internet"]=d.internet==="Fiber optic"?45:d.internet==="DSL"?25:0;
  b["Phone"]=(d.phone==="Yes"?5:0)+(d.lines==="Yes"?5:0);
  b["Add-ons"]=["security","backup","protection","support"].filter(k=>d[k]==="Yes").length*5;
  b["Streaming"]=["tv","movies"].filter(k=>d[k]==="Yes").length*8;
  return{mock:true,amount:Object.values(b).reduce((a,c)=>a+c,0),currency:"Dataset currency (USD)",breakdown:b}},
 async getAnalytics(){ // live: GET /analytics/customers -> customer records array
  if(this.cfg().mode==="live")return this.call("/analytics/customers");await this.delay(300);return SAMPLE},
 async getModelPerformance(){ // live: GET /models/performance -> {regression,classification}
  if(this.cfg().mode==="live")return this.call("/models/performance");return{regression:REG,classification:CLS}},
};
