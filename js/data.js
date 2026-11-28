// Centralised data. REAL = from your project. REF = public IBM Telco dataset counts (verify against your notebook). SAMPLE = generated demo records.
const REAL={total:7043,churned:1869,retained:5174,rate:26.54};
const REF={contract:{"Month-to-month":3875,"One year":1473,"Two year":1695},
 internet:{"DSL":{total:2421,churn:459},"Fiber optic":{total:3096,churn:1297},"No":{total:1526,churn:113}}};
let REG={MAE:0.7893,MSE:1.1052,RMSE:1.0513,R2:0.9988};
let CLS=[{name:"Logistic Regression",Accuracy:79.63,Precision:63.47,Recall:54.81,F1:58.82,desc:"Linear model estimating churn probability; fast and interpretable."},
 {name:"Decision Tree",Accuracy:78.92,Precision:61.77,Recall:54.01,F1:57.63,desc:"Rule-based splits on features; easy to visualise but can overfit."},
 {name:"Random Forest",Accuracy:79.49,Precision:66.28,Recall:46.26,F1:54.49,desc:"Ensemble of trees; highest precision but lowest recall here."}];
const YN=["Yes","No"],YNS=["Yes","No","No internet service"];
const FIELDS=[{k:"gender",l:"Gender",o:["Male","Female"]},{k:"senior",l:"Senior Citizen",o:YN},{k:"partner",l:"Partner",o:YN},{k:"dependents",l:"Dependents",o:YN},
 {k:"tenure",l:"Tenure (months, 0–72)",t:"number",min:0,max:72},{k:"phone",l:"Phone Service",o:YN},{k:"lines",l:"Multiple Lines",o:["Yes","No","No phone service"]},
 {k:"internet",l:"Internet Service",o:["DSL","Fiber optic","No"]},{k:"security",l:"Online Security",o:YNS},{k:"backup",l:"Online Backup",o:YNS},
 {k:"protection",l:"Device Protection",o:YNS},{k:"support",l:"Tech Support",o:YNS},{k:"tv",l:"Streaming TV",o:YNS},{k:"movies",l:"Streaming Movies",o:YNS},
 {k:"contract",l:"Contract",o:["Month-to-month","One year","Two year"]},{k:"paperless",l:"Paperless Billing",o:YN},
 {k:"payment",l:"Payment Method",o:["Electronic check","Mailed check","Bank transfer (automatic)","Credit card (automatic)"]}];
const SAMPLE=(()=>{let s=42;const r=()=>(s=(s*16807)%2147483647)/2147483647,p=a=>a[Math.floor(r()*a.length)];const out=[];
 for(let i=0;i<150;i++){const contract=p(["Month-to-month","Month-to-month","One year","Two year"]),internet=p(["DSL","Fiber optic","Fiber optic","No"]);
 const tenure=Math.floor(r()*72)+1,mc=+(internet==="No"?18+r()*8:(internet==="DSL"?45:75)+r()*30).toFixed(2);
 let pr=.15+(contract==="Month-to-month"?.3:-.1)+(internet==="Fiber optic"?.1:0)-(tenure>36?.15:0);
 out.push({id:(1000+i*7)+"-"+String.fromCharCode(65+i%26)+String.fromCharCode(66+(i*3)%24)+"DEMO",Gender:p(["Male","Female"]),Senior:r()<.16?"Yes":"No",Partner:p(YN),Dependents:r()<.3?"Yes":"No",
 Tenure:tenure,Internet:internet,Contract:contract,Monthly:mc,Total:+(mc*tenure).toFixed(2),Churn:r()<pr?"Yes":"No"});}
 return out})();
