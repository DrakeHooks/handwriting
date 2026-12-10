const $=id=>document.getElementById(id);
const input=$('hiddenInput'),drawing=$('drawing'),status=$('status');
const ns='http://www.w3.org/2000/svg';
const mini=new Map();
let seq=0, activeText='', timer=0, renderer;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let motion=!reduced.matches;
let nextDrop=0;
const currentTime=()=>{
  const time=new Intl.DateTimeFormat('en-US',{hour:'numeric',minute:'2-digit',timeZone:'America/New_York'}).format();
  return "It's "+time+" in Wilmington, NC";
};
function display(result,text){
  drawing.replaceChildren();
  if(!result)return;
  const svg=document.createElementNS(ns,'svg');
  svg.setAttribute('viewBox','0 0 '+result.width+' '+result.height);
  svg.setAttribute('role','img');
  svg.setAttribute('aria-label',text);
  const path=document.createElementNS(ns,'path');
  path.setAttribute('d',result.d);
  path.setAttribute('fill','none');
  path.setAttribute('stroke','currentColor');
  path.setAttribute('stroke-width','1.2');
  path.setAttribute('stroke-linecap','round');
  path.setAttribute('stroke-linejoin','round');
  svg.append(path);drawing.append(svg);
}
function render(){
  activeText=input.value.trim()||currentTime();
  const id=++seq;
  if(mini.has(activeText)){display(mini.get(activeText),activeText);status.textContent='';return;}
  if(!renderer)return;
  status.textContent=mini.size?'Writing…':'Loading handwriting model…';
  renderer.postMessage({id,text:activeText});
}
try{
  renderer=new Worker('./worker.mjs',{type:'module'});
  renderer.onmessage=({data})=>{
    if(data.id!==seq)return;
    if(data.error){status.textContent='Could not render this text. Try typing again.';return;}
    if(mini.size>=32)mini.delete(mini.keys().next().value);
    mini.set(activeText,data.result);
    display(data.result,activeText);
    status.textContent='';
  };
  renderer.onerror=()=>{status.textContent='Could not start the handwriting model. Reload to retry.';};
}catch{status.textContent='This browser could not start the handwriting model.';}
input.addEventListener('input',()=>{seq++;clearTimeout(timer);timer=setTimeout(render,220);});
$('type').addEventListener('click',()=>input.focus());
$('canvas').addEventListener('click',()=>input.focus());
document.addEventListener('keydown',e=>{
  if(!e.ctrlKey&&!e.metaKey&&!e.altKey&&e.key.length===1&&!/^(INPUT|BUTTON|A)$/.test(e.target.tagName))input.focus();
});
$('menu').addEventListener('click',()=>{
  const open=$('linkMenu').classList.toggle('visible');
  $('menu').textContent=open?'/':'\\';
  $('menu').setAttribute('aria-expanded',String(open));
});
function setMotion(){
  $('motion').setAttribute('aria-pressed',String(motion));
  if(!motion)document.querySelectorAll('.falling-pop').forEach(e=>e.remove());
}
function drop(){
  clearTimeout(nextDrop);
  if(!motion||reduced.matches)return;
  const a=new Image();
  a.src='./static/pop.png';a.alt='';a.className='falling-pop';
  a.style.width=80+Math.random()*80+'px';a.style.top='-150px';
  if(Math.random()>.5)a.style.left=Math.random()*20+'vw';else a.style.right=Math.random()*20+'vw';
  a.style.animation='fallFade '+(4+Math.random()*3)+'s linear forwards';
  document.body.append(a);a.addEventListener('animationend',()=>a.remove(),{once:true});
  nextDrop=setTimeout(drop,1800+Math.random()*1800);
}
$('motion').addEventListener('click',()=>{motion=!motion;setMotion();drop();});
reduced.addEventListener('change',()=>{motion=!reduced.matches;setMotion();drop();});
setMotion();drop();render();
setInterval(()=>{if(!input.value.trim())render();},30000);
