# Build self-contained SVG cards. Only aggregate statistics enter the output.
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta,date
from hashlib import sha256
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo
import json,base64,subprocess,os,re

p=Path(__file__).resolve().parent
zone=ZoneInfo('America/Managua')
today=datetime.now(zone).date()
first=today.replace(month=1,day=1)
c,d=Counter(),Counter()
def api(path,query):
 result=subprocess.run(['gh','api','--paginate',path,'--jq',query],capture_output=True,text=True)
 if result.returncode:
  raise SystemExit('GitHub read failed. Check repository selection and token access.')
 return result.stdout.strip()

private=sorted(os.getenv('PRIVATE_REPOS','').split())
if sha256(' '.join(private).encode()).hexdigest()!='1b03621c41624189fc0d2bc9bb0ad4a1e3f44cdb6139f239948c87018569252e':
 raise SystemExit('Private selection does not match the approved list.')
public='node-lab-1 Note_taking_app pacific-ux-signature-assignment ParkingProgram Secure-RAG textbook-adoptions'.split()
snapshot=os.getenv('PRIVATE_SNAPSHOT','') if not os.getenv('GH_TOKEN') else ''
if snapshot:
 if sha256(snapshot.encode()).hexdigest()!='555b51ff92b1e0510c0432c85a2ed1ed94c6152d34cb50b43f991f4a347fa6b6':
  raise SystemExit('Unexpected private snapshot.')
 data=json.loads(snapshot)
 c.update(data['languages'])
 for key,value in data['days'].items():
  day=date.fromisoformat(key)
  if first<=day<=today:d[day]+=value
 os.environ['GH_TOKEN']=os.environ['PUBLIC_TOKEN']
 print('::notice::Public refresh with private snapshot from 2026-12-15.')
elif os.getenv('GITHUB_ACTIONS') and not os.getenv('GH_TOKEN'):
 raise SystemExit('Missing profile read access.')
else:
 print('Refreshing all selected repositories.')
for name in public+([] if snapshot else private):
 path='repos/brandscp/'+name
 info=json.loads(api(path,'{full_name,private}'))
 if info!={'full_name':'brandscp/'+name,'private':name in private}:
  raise SystemExit('Repository identity or visibility changed.')
 c.update(json.loads(api(path+'/languages','.')))
 dates=api(path+f'/commits?per_page=100&author=brandscp&since={first}T06:00:00Z','.[].commit.author.date')
 for ts in dates.splitlines():
  day=datetime.fromisoformat(ts.replace('Z','+00:00')).astimezone(zone).date()
  if first<=day<=today:d[day]+=1
if not c:raise SystemExit('Missing language data')
w,b,g,y,l='#edf3ff','#79a2ff','#9aaecf','#ffe562','#283957'
def txt(x,h,s,z=18,col=w,a='start',extra=''):
 return f'<text x="{x}" y="{h}" font-size="{z}" fill="{col}" text-anchor="{a}" {extra}>{s}</text>'
def line(x,h,X,H,col=l,extra=''):
 return f'<path stroke="{col}" d="M{x} {h} L{X} {H}" {extra}/>'
def dot(x,h,r,col,extra=''):
 return f'<circle cx="{x}" cy="{h}" r="{r}" fill="{col}" {extra}/>'
def start(tag,title):
 return txt(42,44,tag,14,g,'start','letter-spacing="3"')+txt(42,90,title,30)+line(42,117,958,117,l,'stroke-dasharray="8 14"')
css="""<style>
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes travel{to{stroke-dashoffset:-120}}
@keyframes glow{50%{opacity:.44}}
@keyframes expand{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.83)}}
@keyframes blink{50%{opacity:.08}}
@media (prefers-reduced-motion:no-preference){
.ring,.reverse{transform-box:fill-box;transform-origin:center;animation:orbit 38s linear infinite}
.reverse{animation-direction:reverse;animation-duration:56s}
.flow{animation:travel 12s linear infinite}
.beat{animation:glow 4s ease-in-out infinite}
.cursor{animation:blink 1.8s ease-in-out infinite}
.wave{transform-box:fill-box;transform-origin:left;animation:expand 5s ease-in-out infinite}
}
</style>"""
def save(name,H,s):
 s=s.replace('stroke-dasharray="5 7"','class="flow" stroke-dasharray="5 7"').replace('stroke-dasharray="8 7"','class="flow" stroke-dasharray="8 7"').replace('stroke-dasharray="32 12"','class="ring" stroke-dasharray="32 12"')
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1000 {H}" width="1000" height="{H}" font-family="DejaVu Sans Mono,monospace">{css}<defs><radialGradient id="sky" cx="82%" cy="20%" r="80%"><stop stop-color="#101a32"/><stop offset="1" stop-color="#080c18"/></radialGradient></defs><rect x="1" y="1" width="998" height="{H-2}" rx="24" fill="url(#sky)" stroke="#344971"/>{s}</svg>'
 (p/'assets'/(name+'.svg')).write_text(svg+'\n')
s=''.join(line(x,5,x,388,'#101829') for x in range(40,990,40))+''.join(line(5,h,995,h,'#101829') for h in range(40,389,40))
s+=txt(42,48,'BC  /  DEVELOPER PROFILE',15,g,extra='letter-spacing="3"')+txt(42,120,'H E L L O ,   W O R L D .',17,y)
s+=line(295,103,295,123,y,'class="cursor" stroke-width="9"')
s+='<defs><pattern id="type" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#8a9ec1"/><circle cx="2" cy="2" r="1.6" fill="#ffffff"/></pattern></defs>'
for i,t in enumerate(['Brandon Alexander','Cano Perez']):
 s+=txt(38,195+i*65,t,52,"url(#type)",'start','font-weight="bold"')
s+=txt(42,326,'Full-stack developer',25,b)+txt(42,362,'@brandscp   /   brandoncano.blog',18,g)
img=base64.b64encode((p/'avatar.jpg').read_bytes()).decode()
s+=f'<defs><pattern id="dots" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.58" fill="white"/></pattern><mask id="screen"><rect width="1000" height="400" fill="url(#dots)"/></mask><clipPath id="face"><circle cx="785" cy="205" r="150"/></clipPath></defs><image x="635" y="55" width="300" height="300" clip-path="url(#face)" mask="url(#screen)" xlink:href="data:image/jpeg;base64,{img}"/>'
for r,col,ds in [(161,b,'183 20 60 14'),(175,y,'80 190 20 32')]:s+=dot(785,205,r,'none',f'class="{"ring" if r==161 else "reverse"}" stroke="{col}" stroke-dasharray="{ds}"')
s+=line(42,400,958,400)
for i,(k,v) in enumerate([('PUBLIC REPOS','06'),('PRIVATE REPOS','06'),('LANGUAGES',len(c)),('COMMITS · YTD',d.total())]):
 x=44+i*235;s+=txt(x,440,k,15,g)+dot(x+180,435,3,y,'class="beat"')+txt(x,486,v,32)
save('profile',520,s)
s=start('01   /   FOCUS','Problems I work on')
for i,(name,a,e) in enumerate([('Web applications','Parking fees, shifts','and receipts'),('WordPress','Editable listings','and custom themes'),('Learning tools','Language practice','and study notes')]):
 x=42+314*i;s+=txt(x,175,'0'+str(i+1),34,b)+line(x,197,x+272,197)+txt(x,238,name,23)+txt(x,279,a,19,g)+txt(x,306,e,19,g)
 for j in range(24):
  height=5+(j*13+i*7)%28
  s+=line(x+11*j,370-height,x+11*j,370,b,f'class="beat" stroke-width="4" style="animation-delay:-{j/7:.2f}s"')
save('focus',410,s)
s=start('02   /   LANGUAGE MIX','Code across 12 repositories')
for i,(k,v) in enumerate(c.most_common(8)):
 x=43+i%4*235;h=152+i//4*156;col=['#a6afea',y,'#c391ff','#83baff','#6cd6ec','#ff7792','#68aaff','#7ed7c6'][i]
 s+=f'<rect x="{x}" y="{h}" width="46" height="35" rx="7" fill="{col}"/>'+txt(x+23,h+24,escape(dict(JavaScript="JS",Python="Py",TypeScript="TS",PLpgSQL="SQL").get(k,k[:3])),17,'#091022','middle','font-weight="bold"')+txt(x,h+69,escape(k[:14]),21)+txt(x,h+98,f'{100*v/c.total():.1f}%',18,g)+line(x,h+118,x+190,h+118,l,'stroke-width="3"')+line(x,h+118,x+190*v/c.total(),h+118,col,'stroke-width="4"')+dot(x+190*v/c.total(),h+118,4,col,'class="beat"')
save('languages',492,s+txt(43,468,f'Top 8 by bytes   /   Other languages  {100*sum(v for _,v in c.most_common()[8:])/c.total():.1f}%',16,g))
s=start('03   /   PROJECT MAP','Selected work')
for x,h in [(204,205),(796,205),(204,391),(796,391)]:s+=line(500,267,x,h,l,'stroke-dasharray="5 7"')
for x,h,k,n,t,col in [(500,267,'JS','ParkingProgram','Public · Node.js',y),(204,205,'WP','Real estate','Private · PHP',b),(796,205,'TS','Portuguese practice','Private · TypeScript','#64c8ff'),(204,391,'JS','Textbook adoptions','Public · React',y),(796,391,'TS','Note taking','Public · TypeScript','#64c8ff')]:
 r=54 if x==500 else 32
 s+=dot(x,h,r,'#152340',f'stroke="{col}"')+dot(x,h,r+11,'none',f'stroke="{col}" stroke-opacity=".45" stroke-dasharray="32 12"')+txt(x,h+8,k,23,col,'middle')+txt(x,h+r+45,n,22,w,'middle')+txt(x,h+r+73,t,16,g,'middle')
save('projects',530,s)
s=start('04   /   TIMELINE','Repository creation dates')+line(65,246,935,246,b,'stroke-dasharray="8 7"')
for i,(m,n) in enumerate([('MAY','Real estate'),('AUG','Portuguese practice'),('SEP','Note taking'),('NOV','ParkingProgram'),('NOV','Textbook adoptions')]):
 x=133+i*183;h=180 if i%2==0 else 310
 s+=dot(x,246,16,'#192c50',f'stroke="{b}"')+dot(x,246,5,y)+txt(x,h,n,18,w,'middle')+txt(x,h+26,m+' 2026',15,g,'middle')
save('timeline',380,s)
s=start('05   /   YEAR TO DATE','Activity at a glance')
for i,(label,value) in enumerate([('COMMITS',d.total()),('ACTIVE DAYS',len(d)),('BUSIEST DAY',max(d.values(),default=0)),('REPOSITORIES',12)]):
 x=48+i*235
 s+=txt(x,196,value,40)+txt(x,232,label,16,g)+line(x,270,x+187,270,l,'stroke-dasharray="8 7"')+dot(x+8,270,9,b,'class="beat"')
if snapshot:
 s+=txt(48,302,'Private data through Dec 15, 2026',15,g)
save('metrics',316,s)
s=start(f'06   /   JAN 01 — {today:%b %d, %Y}'.upper(),'My commits on default branches')
for i in range((today-first).days+1):
 t=first+timedelta(days=i);x=48+17*((i+first.weekday())//7)
 if t.day==1:s+=txt(x,159,t.strftime('%b'),15,g)
 v=d[t];s+=dot(x,193+27*t.weekday(),2.5 if not v else min(8,4+v), '#1f2a41' if not v else b if v<5 else y,f'class="beat" style="animation-delay:-{i%16/4}s"' if v else "")
save('activity',445,s+txt(44,412,f'{d.total()} commits   /   {len(d)} active days',20)+txt(952,412,'Blue  1–4     Yellow  5+',16,g,'end'))

s=start('07   /   OPEN CHANNEL','Get in touch')
for i,(label,value) in enumerate([('GITHUB','@brandscp'),('WEBSITE','brandoncano.blog')]):
 h=184+i*64
 s+=txt(46,h,'↗',26,b)+txt(100,h,label,16,g)+txt(260,h,value,22)
for radius,col,cls in [(100,b,'ring'),(81,g,'reverse'),(59,y,'ring')]:
 s+=dot(815,200,radius,'none',f'class="{cls}" stroke="{col}" stroke-dasharray="105 28 12 15"')
s+=txt(815,211,'BC',32,w,'middle')
save('contact',340,s)
