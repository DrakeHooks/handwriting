import {makeEngine} from './engine.mjs';
let enginePromise;
let latest=0;
let active=false;
let next;
async function load(cache='default'){
  const [config,binary]=await Promise.all([fetch('./model.json',{cache}),fetch('./weights.bin',{cache})]);
  if(!config.ok||!binary.ok)throw Error('Could not load the handwriting model');
  return makeEngine(await config.json(),new Float32Array(await binary.arrayBuffer()));
}
self.onmessage=async ({data})=>{
  if(!data||!Number.isSafeInteger(data.id)||typeof data.text!=='string')return;
  latest=data.id;
  next=data;
  if(active)return;
  active=true;
  try {
    while(next){
      const {id,text}=next;
      next=undefined;
      try{
        enginePromise??=load().catch(()=>load('reload')).catch(error=>{enginePromise=null;throw error;});
        const engine=await enginePromise;
        const result=id===latest?await engine(text,()=>id!==latest):null;
        if(id===latest)self.postMessage({id,result});
      }catch(error){
        if(id===latest)self.postMessage({id,error:String(error.message||error)});
      }
    }
  }finally{active=false;}
};
