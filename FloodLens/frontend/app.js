const map = L.map("map").setView([17.385, 78.4867], 11);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {maxZoom:19, attribution:'&copy; OpenStreetMap'}).addTo(map);
const markers = L.layerGroup().addTo(map);
const colors = {low:"#f4d35e", moderate:"#ffad4d", high:"#ff784e", critical:"#ff5e6c"};
function esc(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function age(s){const m=Math.max(0,Math.floor((Date.now()-new Date(s).getTime())/60000));return m<1?"Just now":m<60?`${m} min ago`:m<1440?`${Math.floor(m/60)} hr ago`:`${Math.floor(m/1440)} days ago`;}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1);}
async function loadReports(){
 const list=document.getElementById("reports-list");
 try{
  const res=await fetch("/api/reports");if(!res.ok)throw Error();const reports=await res.json();markers.clearLayers();
  reports.forEach(r=>L.circleMarker([r.latitude,r.longitude],{radius:r.severity==="critical"?10:8,color:colors[r.severity],fillColor:colors[r.severity],fillOpacity:.82,weight:2}).bindPopup(`<strong>${cap(r.severity)} waterlogging</strong><br>${esc(r.description||"No additional details")}<br><small>${esc(r.status)} · ${age(r.created_at)}</small>`).addTo(markers));
  document.getElementById("report-count").textContent=`${reports.length} reports · latest 500`;
  list.innerHTML=reports.length?reports.slice(0,9).map(r=>`<article class="report-card"><div class="report-top"><span class="severity-pill">${cap(r.severity)}</span><span class="status-pill">${esc(r.status)}</span></div><p>${esc(r.description||"Waterlogging reported at this location.")}</p><div class="report-meta">${Number(r.latitude).toFixed(4)}, ${Number(r.longitude).toFixed(4)} · ${age(r.created_at)}</div></article>`).join(""):'<p class="empty">No reports yet. Submit the first road-hazard report.</p>';
 }catch(e){list.innerHTML='<p class="empty">Unable to load reports. Check that the backend is running.</p>';document.getElementById("report-count").textContent="Reports unavailable";}
}
document.getElementById("locate-button").addEventListener("click",()=>{
 const msg=document.getElementById("form-message");if(!navigator.geolocation){msg.textContent="Geolocation is not supported.";return;}msg.textContent="Requesting location permission…";
 navigator.geolocation.getCurrentPosition(p=>{document.getElementById("latitude").value=p.coords.latitude.toFixed(6);document.getElementById("longitude").value=p.coords.longitude.toFixed(6);map.setView([p.coords.latitude,p.coords.longitude],15);msg.textContent="Location added. Verify it before submitting.";},()=>msg.textContent="Location unavailable. Enter coordinates manually.",{enableHighAccuracy:true,timeout:10000});
});
document.getElementById("report-form").addEventListener("submit",async e=>{
 e.preventDefault();const form=e.currentTarget,btn=document.getElementById("submit-button"),msg=document.getElementById("form-message");btn.disabled=true;btn.textContent="Submitting…";msg.textContent="";
 try{const res=await fetch("/api/reports",{method:"POST",body:new FormData(form)});const data=await res.json();if(!res.ok)throw Error(data.detail||"Could not submit report.");form.reset();msg.textContent=`Report #${data.id} submitted as unverified.`;await loadReports();map.setView([data.latitude,data.longitude],14);}
 catch(err){msg.textContent=err.message;}finally{btn.disabled=false;btn.innerHTML='Submit hazard report <span>→</span>';}
});
document.getElementById("refresh-button").addEventListener("click",loadReports);loadReports();
