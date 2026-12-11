// Browser port of the original TensorFlow attention RNN's inference loop.
// The public preview is not published until the owner approves releasing its inference weights.
const sigmoid = x => x < 0 ? Math.exp(x) / (1 + Math.exp(x)) : 1 / (1 + Math.exp(-x));
const softplus = x => Math.max(0, x) + Math.log1p(Math.exp(-Math.abs(x)));
const alloc = n => new Float32Array(n);
// Yield to new worker messages without chained timer clamping in background tabs.
const channel = new MessageChannel();
let resume;
channel.port1.onmessage = () => { const done = resume; resume = null; done?.(); };
const turn = () => new Promise(resolve => { resume = resolve; channel.port2.postMessage(0); });

function layer(weights, start, rows, cols) {
  return {
    used: rows * cols + cols,
    compute(x, y) {
      for (let k = 0; k < cols; k++) {
        let s = weights[start + rows * cols + k];
        const row = start + k * rows;
        for (let j = 0; j < rows; j++) s += x[j] * weights[row + j];
        y[k] = s;
      }
    }
  };
}

function recurrent(inputSize, units, dense) {
  const input = alloc(inputSize + units), h = alloc(units), c = alloc(units), z = alloc(units * 4);
  return {
    h,
    step(...values) {
      let offset = 0;
      for (const value of values) { input.set(value, offset); offset += value.length; }
      if (offset !== inputSize) throw Error('Invalid recurrent input');
      input.set(h, inputSize);
      dense.compute(input, z);
      // TensorFlow v1 LSTMCell uses i, j, f, o gate order and forget_bias=1.
      for (let i = 0; i < units; i++) {
        c[i] = c[i] * sigmoid(z[2 * units + i] + 1) + sigmoid(z[i]) * Math.tanh(z[units + i]);
        h[i] = Math.tanh(c[i]) * sigmoid(z[3 * units + i]);
      }
    }
  };
}

function pathFromStrokes(points) {
  const kernel = [-2, 3, 6, 7, 6, 3, -2];
  const smooth = points.map((p, i) => {
    let left = i;
    for (let j = 1; j <= 3 && i - j >= 0 && !points[i - j][2]; j++) left = i - j;
    let right = i;
    while (right < Math.min(points.length - 1, i + 3) && !points[right][2]) right++;
    const xy = [0, 0];
    for (let j = -3; j <= 3; j++) {
      const q = points[Math.max(left, Math.min(right, i + j))];
      xy[0] += q[0] * kernel[j + 3] / 21;
      xy[1] += q[1] * kernel[j + 3] / 21;
    }
    return [...xy, p[2]];
  });
  let sx=0, sy=0, sxy=0, sxx=0;
  for (const [x,y] of smooth) { sx+=x; sy+=y; sxy+=x*y; sxx+=x*x; }
  const n=smooth.length;
  const slope=(sxy-sx*sy/n)/Math.max(0.00001,sxx-sx*sx/n);
  const angle=Math.atan(slope), cos=Math.cos(angle), sin=Math.sin(angle);
  let lx=Infinity, ly=Infinity, hx=-Infinity, hy=-Infinity;
  for (const p of smooth) {
    const [x,y]=p;
    p[0]=3.5*(x*cos+y*sin); p[1]=3.5*(x*sin-y*cos);
    lx=Math.min(lx,p[0]); ly=Math.min(ly,p[1]); hx=Math.max(hx,p[0]); hy=Math.max(hy,p[1]);
  }
  if (!Number.isFinite(hx+hy+lx+ly) || hx-lx < 1 || hy-ly < 1) throw Error('No usable pen strokes');
  let penUp=true;
  const d=smooth.map(([x,y,end])=>{
    const command=penUp?'M':'L';
    penUp=end;
    return command+(x-lx+4).toFixed(2)+','+(y-ly+4).toFixed(2);
  }).join(' ');
  return {d,width:Math.ceil(hx-lx+8),height:Math.ceil(hy-ly+8)};
}

export function makeEngine(config, data) {
  const {alphabet,recurrent:H,attention:A,mixtures:G,layout}=config;
  const W=alphabet.length;
  if (H!==400 || A!==10 || G!==20 || !Array.isArray(layout) || layout.length!==5) throw Error('Unsupported model');
  const expected=[[W+3+H,4*H],[W+3+2*H,4*H],[W+3+2*H,4*H],[W+3+H,3*A],[H,6*G+1]];
  if (layout.some((p,i)=>p[0]!==expected[i][0]||p[1]!==expected[i][1])) throw Error('Unexpected model dimensions');
  let offset=0;
  const planes=layout.map(([rows,cols])=>{
    const l=layer(data,offset,rows,cols); offset+=l.used; return l;
  });
  if (offset!==data.length) throw Error('Incomplete model download');
  const ids=new Map(alphabet.map((c,i)=>[c,i]));
  async function attempt(clean, cancelled, attentionRate) {
    const chars=clean.map(c=>ids.get(c));
    chars.push(ids.get('\0')); // end-of-text token used by encode_ascii
    const n=chars.length;
    const [f1,f2,f3,focus,mixture]=planes;
    const s1=recurrent(W+3,H,f1),s2=recurrent(W+3+H,H,f2),s3=recurrent(W+3+H,H,f3);
    const w=alloc(W), pen=new Float32Array([0,0,1]), focusInput=alloc(W+3+H);
    const loc=alloc(A), al=alloc(A), be=alloc(A), att=alloc(3*A), out=alloc(6*G+1);
    let x=0,y=0,highest=-1,lastAdvance=0,completed=false;
    const points=[];
    const cap=120+60*n;
    for(let step=0;step<cap;step++){
      if (step%12===0) { if(step) await turn(); if(cancelled()) return null; }
      s1.step(w,pen);
      focusInput.set(w);focusInput.set(pen,W);focusInput.set(s1.h,W+3);
      focus.compute(focusInput,att);
      for(let k=0;k<A;k++){
        al[k]=softplus(att[k]);be[k]=Math.max(0.01,softplus(att[A+k]));
        loc[k]+=softplus(att[2*A+k])*attentionRate/25;
      }
      w.fill(0);let best=-1,arg=0;
      for(let i=0;i<140;i++){
        let sum=0;
        for(let k=0;k<A;k++){const q=loc[k]-i;sum+=al[k]*Math.exp(-(q*q)/be[k]);}
        if(sum>best){best=sum;arg=i;}
        if(i<n)w[chars[i]]+=sum;
      }
      if(arg>highest){highest=arg;lastAdvance=step;}
      // A recurrent loop can drag a pen across the page while attention is stuck.
      if(step-lastAdvance>155) return null;
      s2.step(pen,s1.h,w);s3.step(pen,s2.h,w);
      mixture.compute(s3.h,out);
      // The original site's very high bias (796) makes component means dominate.
      // Choose the mode deterministically instead of introducing tiny random noise.
      let mode=0;
      for(let k=1;k<G;k++)if(out[k]>out[mode])mode=k;
      pen[0]=out[4*G+mode];pen[1]=out[5*G+mode];pen[2]=out[6*G]>=0?1:0;
      if(!Number.isFinite(pen[0]+pen[1]))throw Error('Nonfinite pen stroke');
      if(arg>=n || (arg>=n-1 && pen[2])){completed=true;break;}
      x+=pen[0];y+=pen[1];
      points.push([x,y,Boolean(pen[2])]);
    }
    if(!completed || points.length<3) return null;
    try {
      const result=pathFromStrokes(points);
      if(result.height>155 || points.length>150+32*clean.length) return null;
      return result;
    } catch { return null; }
  }
  // Preserve the full-phrase model output when healthy. Restart attention on smaller
  // pieces when it gets stuck, and compose the pieces using their ink baselines.
  const coords = /([ML])(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g;
  function combine(left,right,gap) {
    const medianY = r => {
      const ys=[...r.d.matchAll(coords)].map(m=>Number(m[3])).sort((a,b)=>a-b);
      return ys[Math.floor(ys.length/2)];
    };
    const a=medianY(left), b=medianY(right), baseline=Math.max(a,b);
    const dx=left.width-8+gap;
    const move=(r,x,y)=>r.d.replace(coords,(_,c,u,v)=>c+(Number(u)+x).toFixed(2)+','+(Number(v)+y).toFixed(2));
    return {d:move(left,0,baseline-a)+' '+move(right,dx,baseline-b),
      width:dx+right.width,height:Math.ceil(Math.max(left.height+baseline-a,right.height+baseline-b))};
  }
  async function recover(clean,cancelled) {
    const whole=await attempt(clean,cancelled,1);
    if(whole||cancelled()) return whole;
    if(clean.length<=16) {
      for(const speed of [1.12,0.91]){
        const alternative=await attempt(clean,cancelled,speed);
        if(alternative||cancelled()) return alternative;
      }
    }
    if(clean.length<2) return null;
    const middle=clean.length/2;
    const spaces=clean.map((c,i)=>c===' '?i:-1).filter(i=>i>0&&i<clean.length-1);
    spaces.sort((a,b)=>Math.abs(a-middle)-Math.abs(b-middle));
    const cut=spaces[0]??Math.floor(middle);
    const hasSpace=clean[cut]===' ';
    const left=await recover(clean.slice(0,cut),cancelled);
    if(!left||cancelled()) return null;
    const right=await recover(clean.slice(cut+(hasSpace?1:0)),cancelled);
    return right?combine(left,right,hasSpace?16:4):null;
  }
  return async function draw(raw,cancelled=()=>false) {
    const clean=Array.from(String(raw).normalize('NFKC').replace(/[‘’]/g,"'").replace(/[“”]/g,'"')
        .replace(/[–—]/g,'-').replace(/\s+/g,' ').trim())
      .map(c=>ids.has(c)?c:c.toLowerCase()).filter(c=>ids.has(c)&&c!=='\0').slice(0,80);
    if(!clean.length) return null;
    const result=await recover(clean,cancelled);
    if(!result&&!cancelled()) throw Error('No usable pen strokes after retry');
    return result;
  };
}
