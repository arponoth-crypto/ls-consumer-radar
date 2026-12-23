/* One dot = one company or one app. Positions are computed on the GPU from the dot's number and the scroll position. */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const Q=new URLSearchParams(location.search),REDUCED=matchMedia('(prefers-reduced-motion:reduce)').matches;
const NC=763830,NA=384022;
const WHY=[['kept',183,'Kept. These fit something Lightspeed has said it wants.'],
['Copies of a bigger app',537,'Astrology, stranger chat, short dramas and dating clones with nothing new in them.'],
['Plain tools',498,'Calculators, trackers and utilities. Useful, but not a company.'],
['Built for businesses',417,'The customer is a shop, a school or an office, not a person.'],
['One city, one shop',390,'A local grocery, salon or cab app.'],
['Loans, banks and brokers',310,'Finance apps that sit outside the consumer thesis.'],
['A brand\u2019s own shop',240,'A clothing, skincare or food brand selling through its own app.'],
['Rivals of a Lightspeed company',229,'Same user, same job as something Lightspeed already owns.'],
['Made by a big company',189,'A second app from a large or listed firm.'],
['Coaching centres',166,'An app for one coaching centre, school or course seller.'],
['Faith',100,'Prayer, scripture and temple apps.'],
['Not Indian after all',20,'An Indian address, but the company is somewhere else.'],
['No longer running',6,'Shut, or not updated in a long time.']];
const DEALS=[["ShareChat","2016",0,"IIT Kanpur graduates on their first startup, from small towns"],["magicpin","2016",0,"Ex-Lightspeed venture partner and ex-Nexus VP, who met at Bain"],["Pocket FM","2018",1,"Built mobile content products at Paytm, JioSaavn, Flipkart and Grofers; IIT Kharagpur"],["Foxy","2019",0,"Four co-founders; backgrounds not disclosed"],["Apna","2019",0,"Ex-Apple"],["Uni","2020",0,"Co-founded PayU India and ran Ola Financial Services; co-founder built Ola Money Postpaid"],["Teachmint","2020",1,"IIT Bombay and IIT Delhi alumni from OYO, McKinsey, Swiggy and Roposo"],["Zolve","2021",0,"Co-founded TaxiForSure (sold to Ola for $200M); angel in 40+ startups"],["Kalam Labs","2021",0,"Three 21-year-old founders, built while still in college"],["Lio","2021",0,"Brothers; backgrounds not disclosed"],["Bhanzu","2022",0,"Founder known as the world's fastest human calculator"],["Dpanda","2022",0,"Background not disclosed"],["House of X","2022",0,"A well-known business creator with a co-founder"],["Stable Money","2023",1,"Ex-CEO of Navi Mutual Fund who earlier led Swiggy's expansion to 500+ cities"],["Stimuler","2023",0,"IIT BHU classmates on their first startup, begun in college"],["Emversity","2024",1,"Ex-COO of Unacademy"],["Sumosave","2024",0,"Background not disclosed"],["Seekho","2024",0,"IIT Kanpur friends who worked together at Kuku FM"],["Slikk","2025",0,"Former colleagues at Amazon India; CEO also worked at Perpule (acquired by Amazon)"],["Snabbit","2025",1,"Ex-chief of staff at Zepto"],["Bachatt","2025",1,"Ex-BCG partner; co-founders ex-OYO revenue head and ex-Urban Company product leader"],["Oolka","2025",1,"Ex-chief business officer at Meesho"],["Trackk","2026",0,"Three founders; began as a sub-broker app in 2021"],["SuperLiving","2026",1,"Ex-Meesho, Pocket FM and Amazon; built a startup together earlier"],["Zomint","2026",1,"Ex-product leader at Flipkart and Pine Labs; co-founder runs a finance content platform with 5M+ subscribers"]];
const LS=[["Stable Money",0,0],["Emversity",1,1],["Slikk",0,1],["Snabbit",0,1],["Bachatt",0,1],["Trackk",0,1],["SuperLiving",0,1],["Oolka",1,1],["Zomint",0,1]];
const FAIR=[["DevDham",0,0],["Mave Health",0,0],["Troovy",0,0],["SkinInspired",0,0],["Icanheal",0,0],["Ninecamp Ventures",0,0],["Lifetime Health",0,1],["Tuco",0,0],["The Health Factory",0,0],["Flent",0,0],["First Coffee",0,0],["LehLah",0,1],["Stance Health",0,0],["InnerGize",0,0],["Alienkind",0,0],["Escape Plan",0,0],["Plazza",1,1],["Frex",0,0],["Lumov Health",0,0],["NeoSapien",0,1],["The Stack",0,0],["Cent",1,1],["LNGVTY",0,0],["Foundry",0,0],["Circle",0,1]];

const STEPS=[[763830,'companies registered since January 2023','cut'],[357142,'could be a consumer company','cut'],[384022,'apps read across both stores','apps'],[37531,'made by Indian companies','indian'],[3285,'consumer apps with real users','users'],[183,'fit what Lightspeed says it wants','fit'],[92,'researched, with 51 from the other two doors','research'],[13,'whose customers I heard from','reviews'],[1,'memo','one']];

/* ---------- layout ---------- */
let W=0,H=0,D=1,mob=false,beats=[],KF=[],total=0;
const R={};
const lat=(n,r,o={})=>({t:2,n,r,a:1,m:o.m||60,z:1,k:.62,...o});
function rects(){
  const L=mob?W*.06:W*.43,Rr=mob?W*.94:W-Math.max(20,Math.min(64,W*.04))-64,T=mob?H*.2:H*.12,B=mob?H*.5:H*.9;
  R.full=[0,0,W,H];R.reg=[L,T,Rr-L,B-T];
  R.strip=[L,T,Math.max(16,(Rr-L)*.07),B-T];
  R.right=[L+(Rr-L)*.12,T,(Rr-L)*.88,B-T];
  const c=(w,h)=>{const s=Math.min((Rr-L)/w,(B-T)/h);return[L+((Rr-L)-w*s)/2,T+((B-T)-h*s)/2,w*s,h*s]};
  R.box=c(1,1);R.kept=mob?R.reg:[L,T,(Rr-L)*.62,B-T];
  R.door=mob?[L,B+8,(Rr-L)*.6,40]:[L+(Rr-L)*.72,T+(B-T)*.26,(Rr-L)*.2,(B-T)*.4];
  R.row=mob?c(4,3.4):c(5,3.1);R.one=c(1,1);
}
function scenes(){
  rects();
  const full=lat(NC,R.full,{k:.6}),fx={t:0,n:1e9,a:1},dust={t:1,n:1e9,a:1},none=lat(0,R.full,{a:0});
  const zoom={...full,z:mob?420:760};
  const row=R.reg[3]/WHY.length,sp=Math.min(row/7.6,(R.reg[2]-(mob?172:230))/90);
  R.bins={x:R.reg[0]+(mob?172:230),y:R.reg[1],row,sp};
  const S={fx,dust,none,full,zoom,dim:{...full,a:.13},
    cut:lat(357142,R.reg,{k:.6}),strip:lat(357142,R.strip,{k:.6,a:.8}),
    door:lat(51,R.door,{m:15,k:.5}),
    p1:lat(1751,R.reg,{k:.46}),p2:lat(285,R.reg,{k:.4,m:20}),p3:lat(49,R.reg,{k:.34,m:30}),p4:lat(25,R.box,{k:.34,m:40}),
    a0:lat(NA,R.right,{k:.6}),a1:lat(37531,R.right,{k:.6}),a2:lat(3285,R.right,{k:.56}),
    bins:{t:3,n:3285,a:1,z:1,k:.74,m:9,r:[R.bins.x,R.bins.y,R.bins.row,R.bins.sp]},
    m183:lat(183,R.kept,{k:.5,m:26}),m92:lat(92,R.reg,{k:.44,m:34}),m13:lat(13,R.row,{k:.42,m:74}),m1:lat(1,R.one,{k:.34,m:mob?110:210})};
  const K=(b,q,c,a,n,u,o={})=>({b,q,c:S[c],a:S[a],n,u,g:0,s:1,...o});
  KF=[
   K('start',0,'fx','fx',0,''),K('start',.3,'fx','fx',0,''),
   K('read',0,'dust','none',0,''),K('read',.55,'dust','none',0,''),
   K('people',0,'dust','p1',1751,'news stories about senior people leaving'),K('people',.2,'dust','p1',1751,'news stories about senior people leaving'),
   K('people',.34,'dust','p2',285,'people with names rare enough to trace'),K('people',.44,'dust','p2',285,'people with names rare enough to trace'),
   K('people',.56,'dust','p3',49,'looked up in the company register'),K('people',.64,'dust','p3',49,'looked up in the company register'),
   K('people',.76,'dust','p4',25,'now running a new company'),K('people',.86,'dust','p4',25,'now running a new company'),
   K('miss',0,'dust','none',0,''),K('miss',.5,'dust','none',0,''),
   K('flip',0,'zoom','none',1,'company',{g:1}),K('flip',.12,'zoom','none',1,'company',{g:1}),
   K('flip',.62,'full','none',763830,'companies registered in India since January 2023',{g:1,s:1.95}),K('flip',.8,'full','none',763830,'companies registered in India since January 2023',{g:1,s:1.95}),
   K('when',0,'dim','none',0,'',{g:1}),K('when',.62,'dim','none',0,'',{g:1}),
   K('when',.8,'full','none',763830,'companies',{g:0}),
   K('cut',0,'cut','none',357142,'could be a consumer company'),K('cut',.45,'cut','none',357142,'could be a consumer company'),
   K('apps',0,'strip','a0',384022,'apps read across both stores',{j:1}),K('apps',.45,'strip','a0',384022,'apps read across both stores'),
   K('indian',0,'strip','a1',37531,'apps made by Indian companies'),K('indian',.45,'strip','a1',37531,'apps made by Indian companies'),
   K('users',0,'strip','a2',3285,'consumer apps with real users'),K('users',.45,'strip','a2',3285,'consumer apps with real users'),
   K('fit',0,'none','bins',183,'apps that fit'),K('fit',.6,'none','bins',183,'apps that fit'),
   K('kept',0,'door','m183',183,'apps, plus 51 through the other doors'),K('kept',.5,'door','m183',183,'apps, plus 51 through the other doors'),
   K('research',0,'none','m92',92,'companies researched'),K('research',.45,'none','m92',92,'companies researched'),
   K('reviews',0,'none','m13',13,'companies whose reviews I went through'),K('reviews',.45,'none','m13',13,'companies whose reviews I went through'),
   K('one',0,'none','m1',1,'company'),K('one',.94,'none','m1',1,'company'),K('one',.955,'dust','none',0,'',{g:1}),
   K('test',0,'dust','none',0,'',{g:1}),K('test',.55,'dust','none',0,'',{g:1}),
   K('limits',0,'dust','none',0,''),K('limits',.5,'dust','none',0,''),
   K('end',0,'fx','fx',0,''),K('end',1,'fx','fx',0,'')];
  for(const k of KF){k.i=beats.findIndex(x=>x.id===k.b);k.T=k.i+k.q}
}

/* ---------- WebGL ---------- */
const cv=$('#gl');
const gl=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});
const COMMON=`#version 300 es
precision highp float;precision highp int;
layout(location=0) in float slot;
uniform vec2 uRes;uniform float uDpr,uT,uTp,uU,uUp,uKind,uStep,uG,uZa,uZb,uBandA,uBandB,uBandOn,uLine;
uniform vec2 uMouse,uC;uniform vec3 uTilt;uniform vec4 uHole;uniform vec4 uF;
uniform vec4 uAa,uAb,uBa,uBb,uAr,uBr;uniform float uBin[14];
out vec4 vC;out float vS;
float h1(uint n){n=(n<<13U)^n;n=n*(n*n*15731U+789221U)+1376312589U;return float(n&0x7fffffffU)/2147483647.;}
vec3 hh(float id){uint i=uint(id)*3U+uint(uKind)*7919U;return vec3(h1(i+11U),h1(i*7U+101U),h1(i*13U+1009U));}
/* returns xy, size, alpha */
vec4 place(vec4 a,vec4 b,vec4 r,float id,vec3 h,float t){
  int ty=int(a.x+.5);
  if(ty==0){ /* the funnel */
    float v=pow(h.x,1.55),arm=(floor(h.y*3.)+pow(fract(h.y*3.),1.9))/3.;
    float ang=arm*6.2832+v*6.5+t*(.10+1.15*v*v);
    float rad=uF.z*(.028+.972*pow(1.-v,1.85))*(1.-.24*h.z*h.z);
    vec3 p=vec3(cos(ang)*rad,(v-.5)*uF.w+sin(ang*2.+t)*3.,sin(ang)*rad);
    float c=cos(uTilt.x),s=sin(uTilt.x);p.yz=mat2(c,s,-s,c)*p.yz;
    float pr=1500./(1500.+p.z);
    float al=.34+.5*smoothstep(uF.z,-uF.z,p.z)+.35*v;
    if(uBandOn>.5){al*=(v>=uBandA&&v<uBandB)?1.5:.22;}
    return vec4(uF.xy+p.xy*pr,(.8+1.1*h.z*h.z+.7*v)*pr,al*a.z);
  }
  if(ty==1){
    if(id*uStep>3400.)return vec4(h.xy*uRes,1.,0.);
    vec2 p=fract(h.xy+vec2(t*.004*(h.z-.4),-t*.006*(.3+h.z)))*uRes;
    return vec4(p,1.1+1.5*h.z,.30*a.z);
  }
  if(ty==3){
    int k=0;for(int i=1;i<13;i++){if(id>=uBin[i])k=i;}
    float j=id-uBin[k],col=floor(j/6.),ro=j-col*6.;
    return vec4(r.x+(col+.5)*r.w,r.y+(float(k)+.5)*r.z+(ro-2.5)*r.w,r.w*b.x,a.z);
  }
  float n=max(1.,ceil(a.y/uStep)),cols=max(1.,ceil(sqrt(n*r.z/r.w)-.001)),cell=r.z/cols;
  float rows=ceil(n/cols);if(rows*cell>r.w){cell=r.w/rows;}
  float sl=(b.z>.5)?slot:id;
  float col=mod(sl,cols),ro=floor(sl/cols);
  vec2 o=vec2(r.x+(r.z-cols*cell)*.5,r.y+(r.w-rows*cell)*.5);
  return vec4(o+vec2(col+.5,ro+.5)*cell,cell*b.x,a.z);
}
vec4 where_(float id,vec3 h,float u,float t,out float fall){
  vec4 A=place(uAa,uAb,uAr,id,h,t),B=place(uBa,uBb,uBr,id,h,t);
  float nA=uAa.y/uStep,nB=uBa.y/uStep;bool a=id<nA,b=id<nB;vec4 o;fall=0.;
  if(a&&b){float d=clamp(u*1.45-h.z*.45,0.,1.);d=d*d*(3.-2.*d);o=mix(A,B,d);
    float w=sin(d*3.14159);vec2 k=B.xy-A.xy;o.xy+=vec2(-k.y,k.x)*w*(.10+.16*(h.y-.5))*step(.5,abs(uAa.x-uBa.x)+step(.02,abs(uAa.y-uBa.y)));}
  else if(a){float d=clamp(u*1.7-h.x*.7,0.,1.);o=A;o.x+=(h.y-.5)*uRes.x*.16*d;o.y+=uRes.y*(1.25*d*d-.05*sin(d*3.14));o.w*=1.-smoothstep(.45,1.,d);fall=smoothstep(0.,.25,d);}
  else if(b){float d=clamp(u*1.7-h.x*.7,0.,1.),e=1.-d;o=B;o.x+=(h.y-.5)*uRes.x*.2*e*e;o.y-=uRes.y*1.2*e*e*e;o.w*=smoothstep(0.,.35,d);}
  else{o=A;o.w=0.;}
  float zu=u*u*(3.-2.*u),z=exp(mix(log(uZa),log(uZb),zu));
  o.xy=uC+(o.xy-uC)*z;o.z=min(o.z*z,mix(uAb.y,uBb.y,step(.5,u)));
  if(max(uAa.x>1.5?uAa.y:0.,uBa.x>1.5?uBa.y:0.)>30000.){float j=o.z*1.5*(1.-smoothstep(1.8,3.6,o.z));o.xy+=(h.yx-.5)*j;}
  vec2 m=o.xy-uMouse;float l=length(m);o.xy+=m/max(l,1.)*34.*pow(max(0.,1.-l/120.),2.)*step(o.z,30.);
  return o;
}
vec3 RICE=vec3(.965,.945,.894),TUR=vec3(.961,.659,0.),IND=vec3(.090,.071,.247),MAD=vec3(.894,.251,.353);
vec3 tone(float fall,float band){
  vec3 c=uKind<.5?mix(RICE,IND,uG):TUR;
  if(uBandOn>.5&&band>.5)c=uKind<.5?RICE:TUR;
  return mix(c,MAD,fall*.92);
}
float hole(vec2 p){vec2 d=abs(p-uHole.xy)-uHole.zw;return smoothstep(-6.,26.,length(max(d,0.))+min(max(d.x,d.y),0.));}
`;
const VP=COMMON+`void main(){float id=float(gl_VertexID);vec3 h=hh(id);float f;vec4 o=where_(id,h,uU,uT,f);
 float s=o.z*uDpr;float al=o.w;if(s<1.4){al*=max(.3,s/1.4);s=1.4;}
 al*=hole(o.xy);vS=s;vC=vec4(tone(f,0.),min(1.,al));
 if(al<.004||o.x<-40.||o.x>uRes.x+40.||o.y<-40.||o.y>uRes.y+40.){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}
 gl_Position=vec4(o.x/uRes.x*2.-1.,1.-o.y/uRes.y*2.,0.,1.);gl_PointSize=s;}`;
const FP=`#version 300 es
precision highp float;in vec4 vC;in float vS;out vec4 o;
void main(){float a=vC.a;if(vS>3.){float d=length(gl_PointCoord-.5)*vS;a*=1.-smoothstep(vS*.5-1.2,vS*.5,d);}if(a<.004)discard;o=vec4(vC.rgb*a,a);}`;
const VL=COMMON+`void main(){float id=float(gl_VertexID/2);bool tail=(gl_VertexID&1)==1;vec3 h=hh(id);float f,g;
 vec4 o=where_(id,h,uU,uT,f),q=where_(id,h,uUp,uTp,g);float l=distance(o.xy,q.xy);
 float al=min(o.w,1.)*uLine*smoothstep(1.2,7.,l)*hole(o.xy);vS=1.;vC=vec4(tone(f,0.),tail?0.:al);
 if(al<.004){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec2 p=tail?q.xy:o.xy;gl_Position=vec4(p.x/uRes.x*2.-1.,1.-p.y/uRes.y*2.,0.,1.);}`;
const FL=`#version 300 es
precision highp float;in vec4 vC;in float vS;out vec4 o;void main(){o=vec4(vC.rgb*vC.a,vC.a);}`;
function prog(v,f){const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(h));gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name.replace('[0]','');u[n]=gl.getUniformLocation(p,n)}return{p,u}}
let P,L,buf={},STEP=1,ok=!!gl;
function shuffle(n){const a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=i;let s=1234567;for(let i=n-1;i>0;i--){s=Math.imul(s,1664525)+1013904223|0;const j=((s>>>0)%(i+1));const t=a[i];a[i]=a[j];a[j]=t}return a}
function buffers(){
  for(const[k,n0]of[['c',NC],['a',NA]]){const n=Math.ceil(n0/STEP),s=shuffle(n);
    if(buf[k])for(const x of ['vp','vl'])gl.deleteVertexArray(buf[k][x]);
    const mk=d=>{const v=gl.createVertexArray();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,1,gl.FLOAT,false,0,0);return v};
    const d=new Float32Array(n*2);for(let i=0;i<n;i++)d[2*i]=d[2*i+1]=s[i];buf[k]={n,vp:mk(s),vl:mk(d)}}
  gl.bindVertexArray(null);
  $('#legend').textContent=(STEP===1?'Each dot is one company or one app.':`Each dot is about ${STEP} companies or apps, until the numbers get small.`)+' Built from public information by Anirudh Ponoth. Not affiliated with Lightspeed.';
}
/* small sets always show one dot per item, whatever the density */
const stepFor=(a,b)=>{const m=Math.max(a.t===0||a.t===1?0:a.n,b.t===0||b.t===1?0:b.n);return m&&m<=5000&&a.t>1&&b.t>1?1:STEP};

function size(){
  W=innerWidth;H=innerHeight;mob=W<=820;D=Math.min(devicePixelRatio||1,2);
  cv.width=W*D|0;cv.height=H*D|0;
  beats=$$('.beat').map(e=>({id:e.id,e,h:+e.dataset.h*(mob?.85:1)}));
  let y=0;for(const b of beats){b.y=y;y+=b.h*H}total=y;
  $('#track').style.height=(y+H)+'px';
  scenes();place();
}
/* the dot that sits in the very middle, so the zoom starts on one company */
function centre(){const n=Math.ceil(NC/STEP),cols=Math.ceil(Math.sqrt(n*W/H)-.001);let cell=W/cols;const rows=Math.ceil(n/cols);if(rows*cell>H)cell=H/rows;
  const ox=(W-cols*cell)/2,oy=(H-rows*cell)/2;return[ox+(Math.floor(cols*(mob?.5:.8))+.5)*cell,oy+(Math.floor(rows*(mob?.3:.5))+.5)*cell]}

/* ---------- state from scroll ---------- */
let T=0,Ts=0,seg=0,u=0,uPrev=0,segPrev=0,t0=performance.now(),mouse=[-999,-999],tilt=[0,0],band=null,hole=[-999,-999,0,0];
const yToT=y=>{let i=beats.length-1;while(i>0&&y<beats[i].y)i--;const b=beats[i];return i+Math.min(1,(y-b.y)/(b.h*H))};
const TToY=t=>{const i=Math.min(beats.length-1,Math.floor(t));return beats[i].y+(t-i)*beats[i].h*H};
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};

function draw(kind,k0,k1,t,tp,du){
  const A=k0[kind],B=k1[kind],b=buf[kind];
  const vis=s=>s.t<2||(s.n>0&&s.a>0);if(!vis(A)&&!vis(B))return;
  const st=stepFor(A,B),big=Math.max(A.t<2?1e9:A.n,B.t<2?1e9:B.n);
  let n=Math.min(b.n,Math.ceil(big/st));
  if(A.t===1&&B.t===1)n=Math.min(n,Math.ceil(3400/st)+1);
  const set=(p,o)=>{gl.useProgram(p.p);const U=p.u,s=(k,...v)=>{if(U[k]!=null)gl['uniform'+v.length+'f'](U[k],...v)};
    s('uRes',W,H);s('uDpr',D);s('uT',t);s('uTp',tp);s('uU',u);s('uUp',Math.min(1,Math.max(0,u-du*2.4)));s('uKind',kind==='c'?0:1);s('uStep',st);
    s('uG',k0.g+(k1.g-k0.g)*smooth(.25,.75,u));s('uZa',A.z||1);s('uZb',B.z||1);s('uC',...C);
    s('uBandOn',band?1:0);s('uBandA',band?band[0]:0);s('uBandB',band?band[1]:0);s('uLine',o||0);
    s('uMouse',...mouse);s('uTilt',.40+tilt[1]*.25,0,0);s('uHole',...hole);
    const F=mob?[W*.5,H*.36,W*.56,H*.62]:beatNow==='end'?[W*.75,H*.52,Math.min(W*.205,H*.46),H*.72]:[W*.695,H*.53,Math.min(W*.262,H*.56),H*.74];
    s('uF',F[0]+tilt[0]*14,F[1],F[2],F[3]);
    for(const[q,S]of[['A',A],['B',B]]){const r=S.r||[0,0,1,1];s('u'+q+'a',S.t,S.t<2?1e9:S.n,S.a,0);s('u'+q+'b',S.k||.6,S.m||60,(S.n===NC||S.n===NA)?1:0,0);s('u'+q+'r',...r)}
    if(U.uBin!=null)gl.uniform1fv(U.uBin,BIN)};
  if(Math.abs(du)>1e-5&&!REDUCED){set(L,big>2e5?.16:big>2e4?.3:.6);gl.bindVertexArray(b.vl);gl.drawArrays(gl.LINES,0,n*2)}
  set(P);gl.bindVertexArray(b.vp);gl.drawArrays(gl.POINTS,0,n);
}
const BIN=new Float32Array(14);{let c=0;WHY.forEach((w,i)=>{BIN[i]=c;c+=w[1]});BIN[13]=c}
let C=[0,0],beatNow='start',last=performance.now(),slow=0,frames=0;
const num=$('#num'),unit=$('#unit'),cnt=$('#count');
function frame(now){
  const dt=Math.min(.05,(now-last)/1000);const raw=now-last;last=now;
  Ts+=(T-Ts)*(REDUCED?1:1-Math.exp(-dt*9));if(Math.abs(T-Ts)<1e-5)Ts=T;
  let j=0;while(j<KF.length-2&&KF[j+1].T<=Ts)j++;
  const k0=KF[j],k1=KF[j+1];u=Math.min(1,Math.max(0,(Ts-k0.T)/Math.max(1e-6,k1.T-k0.T)));
  let du=j===segPrev?u-uPrev:0;if(k0.c===k1.c&&k0.a===k1.a)du=0;segPrev=j;uPrev=u;
  const t=(now-t0)/1000;C=centre();
  const g=k0.g+(k1.g-k0.g)*smooth(.25,.75,u);
  const mix=(a,b)=>a+(b-a)*g;const col=[mix(23,245),mix(18,168),mix(63,0)];
  if(ok){gl.viewport(0,0,cv.width,cv.height);gl.clearColor(col[0]/255,col[1]/255,col[2]/255,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    draw('c',k0,k1,t,t-.035,du);draw('a',k0,k1,t,t-.035,du)}
  const st=document.body.style;st.setProperty('--ground',`rgb(${col.map(x=>x|0)})`);st.setProperty('--ink',g>.5?'#17123f':'#f6f1e4');
  document.body.classList.toggle('turned',g>.5);
  text(k0,k1);
  if(document.visibilityState==='visible'&&frames++>30&&frames<400&&!Q.has('step')){slow=slow*.93+raw*.07;if(slow>36&&STEP<20&&frames%60===0){STEP=STEP===1?4:STEP*2.5;buffers();slow=0;frames=31}}
  requestAnimationFrame(frame);
}
function text(k0,k1){
  /* number */
  const has=k0.n>0||k1.n>0,oneGone=k0.b==='one'?1-smooth(.4,.55,Ts-k0.i):1,both=k0.n>0&&k1.n>0&&!k1.j,e=smooth(.05,.95,u);
  let n=both?Math.exp(Math.log(k0.n)+(Math.log(k1.n)-Math.log(k0.n))*e):(k0.n||k1.n);
  const op=both?1:k1.j?(u<.5?1-smooth(0,.35,u):smooth(.6,1,u)):k0.n?1-smooth(0,.35,u):k1.n?smooth(.6,1,u):0;
  if(has){n=both&&e<1&&e>0?Math.round(n):Math.round(u<.5?(k0.n||k1.n):(k1.n||k0.n));num.textContent=n.toLocaleString('en-US');
    num.style.fontStretch=(50+88*Math.min(1,Math.log10(Math.max(1,n))/5.88)).toFixed(1)+'%';
    const w=k0.u==='company'&&n>1?k1.u:u<.5?(k0.u||k1.u):(k1.u||k0.u);if(unit.textContent!==w)unit.textContent=w}
  cnt.style.opacity=op*oneGone;const sc=mob?1:k0.s+(k1.s-k0.s)*smooth(.42,.98,u);cnt.style.transform=sc===1?'':`translateY(${((sc-1)*H*.235).toFixed(1)}px) scale(${sc.toFixed(3)})`;
  /* beats */
  const i=Math.min(beats.length-1,Math.floor(Ts+.12)),q=Ts-i;
  beatNow=beats[i].id;
  beats.forEach((b,m)=>{const d=Ts-m;const l=m===beats.length-1;
    const o=smooth(-.13,-.015,d)*(l?1:1-smooth(leave[b.id]||.6,(leave[b.id]||.6)+.17,d));
    const v=o>.01;if(v||b.v){b.e.style.opacity=o;b.e.style.visibility=v?'visible':'hidden';
      const y=d<0?(1-smooth(-.13,-.015,d))*34:-(smooth(leave[b.id]||.6,(leave[b.id]||.6)+.17,d))*34;
      b.e.style.transform=REDUCED||Math.abs(y)<.05?'':`translateY(${y.toFixed(1)}px)`;
      b.e.style.filter=REDUCED||o>.985||!v?'':`blur(${((1-o)*9).toFixed(1)}px)`;
      const live=o>.5;if(live!==b.live){b.e.inert=!live;b.live=live;if(live)enter(b.id)}}b.v=v});
  $$('#rail button').forEach((x,m)=>x.classList.toggle('on',m===i));
  /* the last dot grows until it is the page */
  const oi=beats.findIndex(b=>b.id==='one'),oq=Ts-oi,sun=$('#sun');
  if(oq>.42&&oq<.975){const d=(mob?110:210),o=R.one,x=o[0]+o[2]/2,y=o[1]+o[3]/2,big=2*Math.hypot(Math.max(x,W-x),Math.max(y,H-y))/d+.1,k=smooth(.44,.93,oq);
    sun.style.visibility='visible';sun.style.transform=`translate(${x-d/2}px,${y-d/2}px) scale(${Math.exp(Math.log(big)*k)})`;sun.style.width=sun.style.height=d+'px'}
  else sun.style.visibility='hidden';
  /* on the full-screen step the dots leave room for the number */
  const fi=beats.findIndex(b=>b.id==='flip'),fq=Ts-fi;
  if(fq>-.15&&fq<1.1){const c=cnt.getBoundingClientRect(),h=span($('#flip h2')),p=$('#flip p').getBoundingClientRect(),m=smooth(.24,.44,fq),L=(a,b)=>a+(b-a)*m;
    const x1=L(h.right+40,num.getBoundingClientRect().right+34),y0=L(c.top-40,c.top-34),y1=L(p.bottom+34,c.bottom+26),z=1-smooth(.84,1,fq);
    hole=z>0?[(x1-60)/2-30,(y0+y1)/2,((x1+60)/2+30)*1,(y1-y0)/2*z]:[-999,-999,0,0]}
  else hole=[-999,-999,0,0];
}
const span=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
const leave={start:.34,read:.62,people:.84,miss:.55,flip:.2,when:.62,cut:.5,apps:.5,indian:.5,users:.5,fit:.62,kept:.55,research:.5,reviews:.5,one:.4,test:.6,limits:.6};

/* ---------- things you can touch ---------- */
function dots(host,items,cols,on,info){
  const g=document.createElement('div');g.className='dots';g.style.gridTemplateColumns=`repeat(${cols},auto)`;
  const tip=info&&Object.assign(document.createElement('p'),{className:'tip',textContent:info.start});
  items.forEach((it,i)=>{const b=document.createElement(info?'button':'button');b.type='button';b.innerHTML='<i></i><span></span>';b.lastChild.textContent=it[0];b.classList.toggle('on',!!on(it));
    if(info){const s=()=>tip.textContent=info.text(it);b.onmouseenter=s;b.onfocus=s;b.onclick=s}else b.tabIndex=-1;g.append(b)});
  host.append(g);if(tip)host.append(tip);return g}
dots($('#deals'),DEALS,5,d=>d[2],{start:(matchMedia('(hover:none)').matches?'Tap':'Point at')+' a deal to see who started it.',text:d=>`${d[0]}, ${d[1]}. ${d[3]}.`.replace('..','.')});
dots($('#nine'),LS,3,d=>d[1]);
const back=$('#back'),bg=[];
for(const[t,l,c]of[['Nine recent Lightspeed deals',LS,3],['25 startups from funding round-ups',FAIR,5]]){const s=document.createElement('section');s.innerHTML='<h3></h3>';s.firstChild.textContent=t;back.append(s);bg.push([dots(s,l,c,d=>d[2]),l])}
function mode(m){const k=m==='people'?1:2;$$('.switch button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===m));
  bg.forEach(([g,l])=>[...g.children].forEach((b,i)=>setTimeout(()=>b.classList.toggle('on',!!l[i][k]),REDUCED?0:i*14)));
  const s=l=>l.filter(x=>x[k]).length;$('#score').textContent=`Found in time: ${s(LS)} of 9 Lightspeed deals and ${s(FAIR)} of the 25 others.`}
$$('.switch button').forEach(b=>b.onclick=()=>mode(b.dataset.m));mode('both');
const WK=[['Seekho',221],['Trackk',199],['Oolka',100],['Zomint',78],['Snabbit',53],['SuperLiving',43],['Emversity',31],['Slikk',21],['Bachatt',15]];
{const w=$('#weeks');w.innerHTML='<div class="band"></div>'+WK.map(([n,v])=>`<div class="r"><div class="b" style="width:${v/235*100}%"><em>${v}</em></div><span>${n}</span></div>`).join('')+'<div class="ax">Weeks on the register before the first funding news. The shaded part is eight months.</div>'}
const bins=$('#bins');if(matchMedia('(hover:none)').matches)$('#why').textContent='Tap a row to see what it means.';WHY.forEach((w,i)=>{const b=document.createElement('button');b.type='button';b.innerHTML='<span></span><b></b>';b.firstChild.textContent=i?w[0]:'Kept';b.lastChild.textContent=w[1];
  const s=()=>{$('#why').textContent=`${i?w[0]:'Kept'}, ${w[1]}. ${w[2].replace(/^Kept\. /,'')}`;$$('button',bins).forEach(x=>x.classList.toggle('sel',x===b))};b.onmouseenter=s;b.onfocus=s;b.onclick=s;bins.append(b)});
function place(){
  {const w=$('#weeks'),b=$('.b',w).parentNode,sp=b.lastChild,cw=b.clientWidth-sp.offsetWidth-14,ba=$('.band',w);Object.assign(ba.style,{right:(sp.offsetWidth+14)+'px',width:cw*35/235+'px',height:(b.offsetHeight*WK.length+12)+'px',bottom:'auto'})}
  const b=R.bins;$$('button',bins).forEach((e,i)=>Object.assign(e.style,{left:R.reg[0]+'px',width:(b.x-R.reg[0])+'px',top:(b.y+i*b.row)+'px',height:b.row+'px'}));
  const d=$('#deals');d.style.left=R.reg[0]+'px';d.style.top=(H*.22)+'px';const n=$('#nine');n.style.left=(R.reg[0]+R.reg[2]*.12)+'px';n.style.top=(H*.27)+'px';
  const s=$$('#doors span');if(s[0]){const r=R.door;Object.assign($('#doors').style,{left:r[0]+'px',top:(r[1]-64)+'px'});s[0].style.top='0px';s[1].style.top='26px'}
}
const VB=[[0,.12],[.12,.24],[.24,.38],[.38,.52],[.52,.66],[.66,.78],[.78,.87],[.87,.94],[.94,1.01]];
STEPS.forEach((s,i)=>{const li=document.createElement('li'),b=document.createElement('button');b.type='button';b.innerHTML='<b></b><span></span>';b.firstChild.textContent=s[0].toLocaleString('en-US');b.firstChild.style.fontStretch=(56+80*Math.log10(Math.max(1.5,s[0]))/5.88)+'%';b.lastChild.textContent=s[1];
  b.onmouseenter=b.onfocus=()=>band=VB[i];b.onmouseleave=b.onblur=()=>band=null;b.onclick=()=>go(beats.findIndex(x=>x.id===s[2]));li.append(b);$('#steps').append(li)});
function enter(id){
  if(REDUCED)return;
  if(id==='when')gsap.fromTo('#weeks .b',{scaleX:0},{scaleX:1,duration:.9,ease:'power3.out',stagger:.05});
  if(id==='read')gsap.fromTo('#deals .on i',{scale:1},{scale:1.45,duration:.5,ease:'back.out(3)',stagger:.06,delay:.25,clearProps:'scale'});
  if(id==='end')gsap.fromTo('#steps li',{x:-18,opacity:0},{x:0,opacity:1,duration:.5,ease:'power3.out',stagger:.04});
}
/* the menu is a small funnel: each bar is as wide as the step's number */
function rail(){const r=$('#rail');r.textContent='';beats.forEach((b,i)=>{const n=Math.max(0,...KF.filter(k=>k.b===b.id&&k.q<.3).map(k=>k.n));const e=document.createElement('button');e.type='button';e.setAttribute('aria-label',$('h1,h2',b.e).textContent);e.title=$('h1,h2',b.e).textContent;const w=b.id==='flip'?46:n?6+40*Math.log10(n)/5.9:4;e.innerHTML=`<i style="width:${w}px"></i>`;e.onclick=()=>go(i);r.append(e)})}

/* ---------- getting around ---------- */
let lenis=null,auto=null;
const lenisOn=()=>{if(REDUCED||typeof Lenis==='undefined')return;lenis=new Lenis({lerp:.11,wheelMultiplier:.9});lenis.on('scroll',()=>T=yToT(scrollY));const f=t=>{lenis.raf(t);requestAnimationFrame(f)};requestAnimationFrame(f)};
const REST={people:.1,flip:0,start:0};
function go(i,dur){i=Math.max(0,Math.min(beats.length-1,i));const y=TToY(i+(REST[beats[i].id]??.06));const far=Math.abs(i-Ts);dur=dur||Math.min(3.4,1.5+far*.32);
  if(lenis)lenis.scrollTo(y+1,{duration:dur,easing:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,force:true});else scrollTo({top:y+1})}
/* arrow keys stop at every change, including the ones inside a step */
const STOPS=()=>{const s=[];beats.forEach((b,i)=>{if(b.id==='people')s.push(i+.1,i+.39,i+.6,i+.82);else if(b.id==='flip')s.push(i+.05,i+.7);else s.push(i+(REST[b.id]??.06))});return s};
function hop(d){const s=STOPS();let i;if(d>0)i=s.findIndex(x=>x>aim+.03);else{i=s.length-1;while(i>0&&s[i]>=aim-.03)i--}if(i<0)return;aim=s[i];const y=TToY(aim)+1,dur=Math.abs(aim-Ts)>.9?2.3:1.7;
  if(lenis)lenis.scrollTo(y,{duration:(beats[Math.floor(aim)].id==='flip'&&aim%1>.5)?3.6:dur,easing:x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,force:true});else scrollTo({top:y})}
let aim=0;
addEventListener('scroll',()=>{T=yToT(scrollY)},{passive:true});
addEventListener('wheel',()=>{stop();setTimeout(()=>aim=T,350)},{passive:true});addEventListener('touchmove',()=>{stop();aim=T},{passive:true});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;const k=e.key,btn=e.target.closest&&e.target.closest('button,a');
  if(k==='ArrowDown'||k==='ArrowRight'||k==='PageDown'||(k===' '&&!btn)){e.preventDefault();stop();hop(1)}
  else if(k==='ArrowUp'||k==='ArrowLeft'||k==='PageUp'){e.preventDefault();stop();hop(-1)}
  else if(k==='Home'){e.preventDefault();aim=0;go(0)}else if(k==='End'){e.preventDefault();aim=beats.length-1;go(aim)}
  else if(k==='h')document.body.classList.toggle('quiet')});
addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mouse=[e.clientX,e.clientY];gsap.to(tilt,{0:e.clientX/W-.5,1:e.clientY/H-.5,duration:1.1,ease:'power2.out',overwrite:true})}},{passive:true});
document.addEventListener('pointerleave',()=>mouse=[-999,-999]);
function stop(){if(auto){clearTimeout(auto);auto=null;$('#play').textContent='Play it through'}}
$('#play').onclick=()=>{if(auto)return stop();$('#play').textContent='Pause';if(Ts>beats.length-1.3){aim=0;go(0,.9)}const step=()=>{const s=STOPS();if(aim>=s[s.length-1]-.03)return stop();hop(1);const b=beats[Math.floor(aim)].id;auto=setTimeout(step,b==='people'?3600:b==='flip'?5200:b==='fit'?7000:5600)};auto=setTimeout(step,1200)};
$('.me').onclick=e=>{e.preventDefault();aim=0;go(0)};

/* ---------- start ---------- */
function boot(){
  if(ok){try{P=prog(VP,FP);L=prog(VL,FL)}catch(e){console.error(e);ok=false}}
  STEP=+Q.get('step')||(innerWidth<=820||(navigator.hardwareConcurrency||8)<4?10:1);
  size();if(ok)buffers();rail();lenisOn();
  if(Q.has('at')){const t=+Q.get('at');scrollTo(0,TToY(t));T=Ts=aim=t}else T=Ts=aim=yToT(scrollY);
  addEventListener('resize',()=>{const t=T;size();rail();scrollTo(0,TToY(t))});
  requestAnimationFrame(frame);document.documentElement.classList.add('ready')}
if('scrollRestoration' in history)history.scrollRestoration='manual';
boot();
