function drawLineChart(canvasId, labels, data, color='#3b82f6'){
  const canvas=document.getElementById(canvasId);
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  const W=canvas.offsetWidth; const H=canvas.offsetHeight;
  canvas.width=W; canvas.height=H;
  ctx.clearRect(0,0,W,H);
  if(!data.length) return;
  const pad={top:20,right:20,bottom:30,left:40};
  const cW=W-pad.left-pad.right; const cH=H-pad.top-pad.bottom;
  const max=Math.max(...data,1); const min=0;
  const xStep=cW/(labels.length-1||1);
  const yScale=cH/(max-min);
  // Grid
  ctx.strokeStyle='rgba(42,51,71,0.6)'; ctx.lineWidth=1;
  for(let i=0;i<=4;i++){
    const y=pad.top+cH-(cH/4*i);
    ctx.beginPath(); ctx.moveTo(pad.left,y); ctx.lineTo(pad.left+cW,y); ctx.stroke();
    ctx.fillStyle='#4a5568'; ctx.font='10px JetBrains Mono';
    ctx.fillText(Math.round(min+(max-min)/4*i),2,y+4);
  }
  // X labels
  ctx.fillStyle='#4a5568'; ctx.font='10px JetBrains Mono'; ctx.textAlign='center';
  labels.forEach((l,i)=>{
    if(i%(Math.ceil(labels.length/6))===0)
      ctx.fillText(String(l).slice(5),pad.left+i*xStep,H-8);
  });
  // Gradient fill
  const grad=ctx.createLinearGradient(0,pad.top,0,pad.top+cH);
  grad.addColorStop(0,color+'33'); grad.addColorStop(1,color+'00');
  ctx.beginPath();
  data.forEach((v,i)=>{
    const x=pad.left+i*xStep; const y=pad.top+cH-(v-min)*yScale;
    i===0?ctx.moveTo(x,y):ctx.lineTo(x,y);
  });
  ctx.lineTo(pad.left+(data.length-1)*xStep,pad.top+cH);
  ctx.lineTo(pad.left,pad.top+cH); ctx.closePath();
  ctx.fillStyle=grad; ctx.fill();
  // Line
  ctx.beginPath(); ctx.strokeStyle=color; ctx.lineWidth=2.5;
  ctx.lineJoin='round'; ctx.lineCap='round';
  data.forEach((v,i)=>{
    const x=pad.left+i*xStep; const y=pad.top+cH-(v-min)*yScale;
    i===0?ctx.moveTo(x,y):ctx.lineTo(x,y);
  });
  ctx.stroke();
  // Dots
  data.forEach((v,i)=>{
    const x=pad.left+i*xStep; const y=pad.top+cH-(v-min)*yScale;
    ctx.beginPath(); ctx.arc(x,y,3.5,0,Math.PI*2);
    ctx.fillStyle=color; ctx.fill();
    ctx.strokeStyle=W<400?color:'#161b27'; ctx.lineWidth=2; ctx.stroke();
  });
}

function drawBarChart(canvasId, labels, data, color='#8b5cf6'){
  const canvas=document.getElementById(canvasId);
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  const W=canvas.offsetWidth; const H=canvas.offsetHeight;
  canvas.width=W; canvas.height=H;
  ctx.clearRect(0,0,W,H);
  if(!data.length) return;
  const pad={top:20,right:15,bottom:40,left:40};
  const cW=W-pad.left-pad.right; const cH=H-pad.top-pad.bottom;
  const max=Math.max(...data,1);
  const barW=cW/data.length*0.65; const gap=cW/data.length;
  // Grid
  ctx.strokeStyle='rgba(42,51,71,0.6)'; ctx.lineWidth=1;
  for(let i=0;i<=4;i++){
    const y=pad.top+cH-(cH/4*i);
    ctx.beginPath(); ctx.moveTo(pad.left,y); ctx.lineTo(pad.left+cW,y); ctx.stroke();
    ctx.fillStyle='#4a5568'; ctx.font='10px JetBrains Mono';
    ctx.fillText(Math.round(max/4*i),2,y+4);
  }
  data.forEach((v,i)=>{
    const x=pad.left+i*gap+(gap-barW)/2;
    const barH=v/max*cH;
    const y=pad.top+cH-barH;
    const grad=ctx.createLinearGradient(0,y,0,y+barH);
    grad.addColorStop(0,color); grad.addColorStop(1,color+'66');
    ctx.fillStyle=grad;
    ctx.beginPath();
    ctx.roundRect(x,y,barW,barH,3);
    ctx.fill();
    ctx.fillStyle='#4a5568'; ctx.font='9px JetBrains Mono'; ctx.textAlign='center';
    const label=String(labels[i]).length>8?String(labels[i]).slice(0,7)+'…':String(labels[i]);
    ctx.fillText(label,x+barW/2,H-6);
  });
}

function drawDonutChart(canvasId, labels, data, colors){
  const canvas=document.getElementById(canvasId);
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  const W=canvas.offsetWidth; const H=canvas.offsetHeight;
  canvas.width=W; canvas.height=H;
  ctx.clearRect(0,0,W,H);
  const total=data.reduce((s,v)=>s+parseInt(v),0);
  if(!total) return;
  const cx=W/2; const cy=H/2;
  const R=Math.min(cx,cy)-20; const r=R*0.58;
  let angle=-Math.PI/2;
  data.forEach((v,i)=>{
    const slice=parseInt(v)/total*Math.PI*2;
    ctx.beginPath(); ctx.moveTo(cx,cy);
    ctx.arc(cx,cy,R,angle,angle+slice);
    ctx.closePath(); ctx.fillStyle=colors[i%colors.length]; ctx.fill();
    angle+=slice;
  });
  ctx.beginPath(); ctx.arc(cx,cy,r,0,Math.PI*2);
  ctx.fillStyle='#161b27'; ctx.fill();
  ctx.fillStyle='#e2e8f0'; ctx.font='bold 16px Inter'; ctx.textAlign='center'; ctx.textBaseline='middle';
  ctx.fillText(total,cx,cy-8);
  ctx.fillStyle='#4a5568'; ctx.font='10px JetBrains Mono';
  ctx.fillText('total',cx,cy+10);
}
