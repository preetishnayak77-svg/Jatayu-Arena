const data={"Monuments of India":["Taj Mahal — Agra","Red Fort — Delhi","Qutub Minar — Delhi","Hawa Mahal — Jaipur","Konark Sun Temple — Odisha","Gateway of India — Mumbai"],"Temples":["Jagannath Temple — Puri","Meenakshi Temple — Madurai","Kashi Vishwanath — Varanasi","Brihadiswarar Temple — Thanjavur","Somnath Temple — Gujarat"],"Ports & Harbours":["Mumbai Harbour","Kochi Port","Visakhapatnam Port","Chennai Harbour","Paradip Port"],"Mountains":["Himalayan valleys","Kashmir mountains","Ladakh ranges","Western Ghats","Nilgiri Hills"],"Waterfalls":["Dudhsagar Falls","Jog Falls","Athirappilly Falls","Nohkalikai Falls","Barehipani Falls"],"Jungles & Nature":["Kaziranga landscape","Sundarbans mangroves","Western Ghats rainforest","Jim Corbett forest","Periyar forest and lake"],"Foreign Buildings & Bridges":["Eiffel Tower — Paris","Tower Bridge — London","Golden Gate Bridge — San Francisco","Colosseum — Rome","Sydney Harbour Bridge"],"Festivals":["Durga Puja — Kolkata","Rath Yatra — Puri","Diwali — India","Holi — India","Onam — Kerala"],"Market Areas":["Chandni Chowk — Delhi","Johari Bazaar — Jaipur","New Market — Kolkata","Crawford Market — Mumbai","Istanbul Grand Bazaar"],"Wildlife & Bird Environments":["Chilika Lake birds","Bharatpur bird sanctuary","Kaziranga wildlife","Sundarbans wetlands"]};
const icons=["🏛️","🛕","⚓","🏔️","🌊","🌳","🌉","🎆","🏙️","🦅"],$=s=>document.querySelector(s);let cat="",sub="",tod="Day";
function showStudio(ok){$("#auth").hidden=ok;$("#studio").hidden=!ok}
async function auth(){try{const r=await fetch("/api/auth/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({username:$("#username").value,password:$("#password").value})});const j=await r.json();if(!r.ok)throw Error(j.detail||"Login failed");$("#authnotice").textContent="Signed in.";showStudio(true)}catch(e){$("#authnotice").textContent=e.message}}
$("#login").onclick=auth;
$("#logout").onclick=async()=>{await fetch("/api/auth/logout",{method:"POST"});showStudio(false)};
fetch("/api/auth/me").then(r=>r.json()).then(j=>showStudio(j.authenticated)).catch(()=>showStudio(false));
Object.keys(data).forEach((name,i)=>{const b=document.createElement("button");b.className="category";b.innerHTML=`<span>${icons[i]}</span><b>${name}</b>`;b.onclick=()=>{cat=name;sub="";document.querySelectorAll(".category").forEach(x=>x.classList.remove("active"));b.classList.add("active");$("#subs").innerHTML="";data[name].forEach(s=>{const c=document.createElement("button");c.className="chip";c.textContent=s;c.onclick=()=>{sub=s;document.querySelectorAll(".chip").forEach(x=>x.classList.remove("active"));c.classList.add("active")};$("#subs").append(c)})};$("#cats").append(b)});
[["Day","☀️"],["Noon","🌞"],["Dawn","🌅"],["Dusk","🌇"],["Night","🌙"]].forEach(([t,e])=>{const b=document.createElement("button");b.className="time"+(t==="Day"?" active":"");b.innerHTML=`<span>${e}</span><b>${t}</b>`;b.onclick=()=>{tod=t;document.querySelectorAll(".time").forEach(x=>x.classList.remove("active"));b.classList.add("active")};$("#times").append(b)});
$("#go").onclick=async()=>{if(!cat||!sub){alert("Choose a main topic and a subtopic first.");return}const p={category:cat,subtopic:sub,format:"short",time_of_day:tod,weather:$("#weather").value,season:$("#season").value},n=$("#notice");try{let r=await fetch("/api/jobs",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(p)}),j=await r.json();if(!r.ok)throw Error(j.detail||"Could not start");let done=false;while(!done){await new Promise(x=>setTimeout(x,4000));r=await fetch("/api/jobs/"+j.job_id);const s=await r.json();if(!r.ok)throw Error(s.detail||"Could not read job");n.textContent=(s.stage||s.status)+" · "+(s.progress||0)+"%";if(s.status==="completed"){n.innerHTML="Diagnostic preview ready (one 7-second clip; silent MP4). <a href='"+s.download_url+"'>Download preview MP4</a>";done=true}else if(s.status==="failed"){n.textContent=s.error||"Generation failed";done=true}}}catch(e){n.textContent=e.message}};
async function refreshEngineStatus(){
  const el=$("#engineStatus");
  if(!el)return;
  try{
    const r=await fetch("/api/status",{cache:"no-store"});
    const s=await r.json();
    if(!r.ok)throw Error("Status check failed");
    if(s.engine_status==="reachable_unverified"){
      el.textContent="Video engine: REACHABLE, NOT VERIFIED. "+s.engine_detail+" Start a diagnostic test to confirm MP4 generation.";
    }else{
      el.textContent="Video engine: UNAVAILABLE. "+(s.engine_detail||"The generation service could not be reached.");
    }
  }catch(e){
    el.textContent="Video engine: STATUS UNKNOWN. "+e.message;
  }
}
refreshEngineStatus();
