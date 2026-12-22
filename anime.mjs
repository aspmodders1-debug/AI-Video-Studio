import {createCanvas,Path2D} from '@napi-rs/canvas'
import {readFileSync} from 'node:fs'
import {once} from 'node:events'
const {seed,scenes,length,vertical}=JSON.parse(readFileSync('Export/storyboard.json'))
const W=vertical?720:1280,H=vertical?1280:720,canvas=createCanvas(W,H),c=canvas.getContext('2d')
const {sin,cos,PI}=Math,ink='#211d38'
const rand=i=>Math.abs(sin(i*317.77+seed)*7451)%1
function oval(x,y,w,h,col){c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,0,0,2*PI);c.fill()}
function box(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function shape(d,color,stroke=0){let p=new Path2D(d);c.fillStyle=color;c.fill(p);if(stroke){c.lineWidth=stroke;c.strokeStyle=ink;c.stroke(p)}}
function grad(y,h,...cols){let g=c.createLinearGradient(0,y,0,h);cols.forEach((v,i)=>g.addColorStop(i/(cols.length-1),v));return g}
function sky(s,t){
 const night=s.light==='night',day=s.light==='day',y=H*.68
 box(0,0,W,H,grad(0,y,...(night?['#0a1036','#413977','#cf84ae']:day?['#196ccb','#6cd7f4','#fff6ca']:['#443c88','#eb7994','#ffda87'])))
 let sun=W*.73
 for(let i=0;i<10;i++)oval(sun,H*.32,65+i*16,65+i*16,'#ffffd310')
 oval(sun,H*.32,64,64,'#fff9d8')
 if(night)for(let i=0;i<140;i++)oval(rand(i)*W,rand(i+200)*y,1.2,1.2,'#fffef9')
 for(let i=0;i<15;i++){
  let x=(rand(i+8)*(W+500)+t*9)%(W+500)-250,b=rand(i+37)*H*.45+90
  for(let j=0;j<9;j++)oval(x+j*22,b,48,8+rand(i*13+j)*25,night?'#998ad01a':'#fff4df45')
 }
 for(let k=0;k<3;k++){
  let d='M-50 '+H
  for(let x=-50;x<W+60;x+=30)d+=' L'+x+' '+(y-(s.place==='mountain'?230:90)+k*42+sin(x*.009+k+seed)*67+rand(x+k)*24)
  shape(d+' V'+H+'Z',['#876c9d','#555383','#30395f'][k])
 }
 if(s.place==='city')for(let i=0;i<W/55+2;i++){
  let x=i*55-25-t*3%25,b=y-rand(i)*255
  box(x,b,56,300,'#282845')
  for(let j=0;j<30;j++)if(rand(i*30+j)>.48)box(x+6+j%3*16,b+9+Math.floor(j/3)*22,8,10,'#ffca85')
 }
 if(s.place==='forest')for(let i=0;i<14;i++){
  let x=rand(i)*W;box(x,0,13+i*2,H,'#1a3045')
  for(let j=0;j<5;j++)oval(x+80*sin(j),rand(i+j)*H*.21,102,110,'#174055')
 }
 if(s.place==='sea'){
  box(0,y,W,H,grad(y,H,'#63bad1','#183970'))
  for(let i=0;i<240;i++){
   let x=rand(i)*W
   box(x,y+rand(i+44)*H*.32+sin(i+t*3)*3,rand(i+20)*60,2,Math.abs(x-sun)<90?'#ffe6ac':'#bdefff80')
  }
 }
 box(0,H*.87,W,H*.14,grad(H*.87,H,'#49456b','#15182e'))
 if(['forest','meadow','mountain'].includes(s.place))for(let i=0;i<W;i+=3){
  let x=i,h=rand(i)*65
  shape('M'+x+' '+H*.89+'l'+(sin(t*2+i)*8+10)+' -'+h+' l-3 '+h+'Z','#213445')
  if(i%15===0)oval(x+8,H*.89-h,4,3,'#ffca90')
 }
}
function hero(s,t,x,scale,id){
 let n=seed+id*37,hair=['#29213c','#673447','#20354f','#693b32'][n%4],coat=['#cf4256','#138887','#6357ad','#d57936'][Math.floor(n/7)%4]
 let skin=['#ffdbbc','#eeaf8b','#c58465'][n%3],run=s.action==='run',moving=run||s.action==='walk'
 let phase=t*(run?12:6)+id*2,stride=moving?sin(phase)*(run?.85:.46):0
 c.save();c.translate(x,H*.88);c.scale(scale*(id?-1:1),scale)
 oval(0,0,86,9,'#12142c75')
 c.translate(0,-120-(moving?Math.abs(cos(phase))*9:0)-(s.action==='jump'?Math.max(0,sin(t*4))*72:0))
 for(let side of [-1,1]){
  c.save();c.translate(side*18,0);c.rotate(stride*side)
  shape('M-18 -10H18L14 58H-15Z','#343453',3)
  c.translate(0,52);c.rotate(moving?Math.max(0,cos(phase)*side)*.85:0)
  shape('M-15 -6H14L12 50H-12Z','#292943',3)
  shape('M-13 44H12Q41 53 30 65H-14Z',ink);box(-13,61,44,4,'#eddabb');c.restore()
 }
 c.translate(0,2*sin(t*3));c.rotate(run?.14:0)
 shape('M-42 -118Q-116 '+(-160+sin(t*5)*17)+' -172 -111L-151 -103L-162 -90Q-104 -121 -39 -92Z','#f7ad4c',3)
 for(let side of [-1,1]){
  c.save();c.translate(side*45,-89);c.rotate(side===1&&s.action==='wave'?-2.6+sin(7*t)*.22:-side*.2-stride*side)
  oval(0,90,12,16,skin);shape('M-18 0Q0 -30 18 0L15 82H-14Z',coat,4);box(-14,72,29,9,ink);c.restore()
 }
 shape('M-46 -102Q0 -124 46 -102L55 18Q0 28 -55 18Z',coat,4)
 shape('M-45 -80L-20 10L50 0L53 18H-53Z','#251a474b');box(0,-97,4,113,ink)
 oval(0,-109,61,24,'#ffbe59');oval(-12,-116,47,12,'#ffde8d')
 c.translate(0,-191);c.rotate(.045*sin(t*2+id))
 oval(0,-10,99,105,ink);oval(0,-14,96,99,hair)
 if(n%2)oval(-76,-82,46,43,hair)
 for(let side of [-1,1])oval(side*80,22,15,21,skin)
 shape('M-81 -20Q-88 56 0 79Q84 56 81 -20L55 -68H-58Z',skin,3)
 for(let side of [-1,1]){
  c.save();c.translate(side*36,12);c.scale(side,1)
  oval(7,29,16,6,'#e96e745e')
  if((t+id*.4)%3<.14||s.action==='smile')shape('M-17 5Q0 -22 22 4Q0 -10 -17 9Z',ink)
  else{
   oval(0,1,20,22,'#fffaf3');oval(-2,0,15,22,ink);oval(-2,7,12,13,'#419fad');oval(-2,1,8,15,ink)
   oval(-7,-9,5,6,'white');oval(5,12,3,3,'white')
   shape('M-21 -4Q-10 -33 24 -21L30 -26L20 -12Q-6 -24 -21 -4Z',ink)
  }
  shape('M-19 -31Q1 -43 20 -34Q1 -38 -19 -27Z',ink);c.restore()
 }
 if(s.action==='smile')shape('M-13 43H13Q0 67 -13 43','#913d50')
 else oval(0,48,6,1.6+Math.max(0,sin(t*19))*3,'#853e4c')
 shape('M-90 -7Q-100 -120 9 -111Q110 -102 88 26L66 -31L74 2L27 -49L37 -13L-7 -43L-28 -11L-19 -55L-61 -20L-68 26Z',hair,3)
 shape('M-77 -54Q-29 -111 49 -78L22 -79L36 -71L-12 -80L-7 -75Z','#ffffff26')
 box(-75,-36,21,5,'#ffd289');box(-76,-27,17,4,'#ffd289')
 c.restore()
}
for(let frame=0,index=0;frame<Math.ceil(length*24);frame++){
 const t=frame/24
 while(index+1<scenes.length&&scenes[index+1].start<=t)index++
 const s=scenes[index],u=(t-s.start)/Math.max(.1,s.end-s.start)
 c.save();let z=1+.045*Math.min(1,u)
 c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2);sky(s,t)
 let close=index%3===1&&!s.pair&&!['run','walk','jump'].includes(s.action)
 let scale=s.pair?Math.min(W/530,H/620):close?H/370:H/610
 let x=s.pair?W*.29:['walk','run'].includes(s.action)?W*(.26+.46*u):W*.48
 if(close)c.translate(0,H*(vertical?.30:.19))
 hero(s,t,x,scale,0)
 if(s.pair)hero(s,t,W*.72,scale*.95,1)
 c.restore()
 for(let j=0;j<(s.rain?150:33);j++){
  let x=(rand(j)*W+t*29)%W,y=(rand(j+9)*H+t*(s.rain?680:27))%H
  if(s.rain)box(x,y,1.5,25,'#ddfaff90')
  else oval(x,y,2+rand(j)*3,2,'#ffe1a296')
 }
 box(0,0,W,H,'rgba(12,10,32,'+Math.max(0,1-(length-t)*2)+')')
 if(!process.stdout.write(canvas.toBuffer('image/jpeg',92)))await once(process.stdout,'drain')
}
