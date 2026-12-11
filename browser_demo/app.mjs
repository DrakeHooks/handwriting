const $=id=>document.getElementById(id);
const input=$('hiddenInput'),drawing=$('drawing'),status=$('status');
const ns='http://www.w3.org/2000/svg';
const mini=new Map();
let seq=0, activeText='', timer=0, renderer;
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
  if(document.hidden)return;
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
render();
document.addEventListener('visibilitychange',()=>{if(!document.hidden)render();});
setInterval(()=>{if(!input.value.trim())render();},30000);
