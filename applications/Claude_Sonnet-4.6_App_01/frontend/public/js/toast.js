const ICONS={success:'✓',error:'✕',info:'ℹ',warning:'⚠'};
function toast(msg,type='info',duration=3500){
  const el=document.createElement('div');
  el.className=`toast toast-${type}`;
  el.innerHTML=`<span>${ICONS[type]||''}</span><span>${msg}</span>`;
  document.getElementById('toast-container').appendChild(el);
  setTimeout(()=>{el.style.opacity='0';el.style.transform='translateX(16px)';el.style.transition='0.25s ease';setTimeout(()=>el.remove(),280);},duration);
}
function showErrors(errors,bannerId){
  const b=document.getElementById(bannerId);
  if(!b) return;
  if(!errors||!errors.length){b.classList.remove('show');return;}
  b.innerHTML=errors.map(e=>e.msg||e.message||String(e)).join('<br>');
  b.classList.add('show');
}
