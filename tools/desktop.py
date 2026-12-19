"""Windows desktop for the about-me README. No JavaScript or remote SVG resources.

python tools/desktop.py                  redraw the two panels from data/
python tools/desktop.py /path/to/site    also rebuild the static desktop using
    index.html and wallpapers/wall.jpg from sfazliddinov385.github.io.
"""
import base64
import json
import math
import re
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "desktop"
UI = "Segoe UI, Tahoma, Arial, sans-serif"
MONO = "Consolas, Lucida Console, DejaVu Sans Mono, monospace"
ICONS = {}


def data(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))


def rect(x, y, w, h, fill, stroke="none", radius=0, attrs=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" {attrs}/>')


def text(x, y, label, size=16, color="#111", attrs=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>{escape(str(label))}</text>'


def path(d, stroke, weight=1, fill="none", attrs=""):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{weight}" fill="{fill}" {attrs}/>'


def gradient(name, stops, direction='x2="0" y2="1"'):
    return f'<linearGradient id="{name}" {direction}>' + ''.join(
        f'<stop offset="{at}%" stop-color="{color.split("/")[0]}" stop-opacity="{color.split("/")[-1] if "/" in color else 1}"/>'
        for at, color in stops) + '</linearGradient>\n'


GLASS = ''.join([
    gradient('frame', [(0,'#dceefe'), (6,'#aeccea'), (17,'#95bce1'), (72,'#a6c9ec'), (100,'#c8e7ff')]),
    gradient('glint', [(0,'white/0'),(6,'white/.33'),(6.3,'white/.04'),(9,'white/.45'),(9.2,'white/0'),
                       (24,'white/0'),(24.2,'white/.25'),(27,'white/.03'),(29,'white/.21'),(29.3,'white/0'),
                       (52,'white/0'),(56,'white/.22'),(56.3,'white/0'),(64,'white/.18'),(64.4,'white/0'),
                       (76,'white/.24'),(79.3,'white/0'),(93,'white/0'),(94,'white/.28'),(96,'white/0')],
             'x2="1" y2=".25"'),
    gradient('ctl',[(0,'#e6f3ff'), (46,'#a2c6e9'), (51,'#6896c2'), (100,'#a5d3f2')]),
    gradient('close',[(0,'#ffc0ab'), (46,'#ec8873'), (51,'#b33112'), (92,'#df6341'), (100,'#ffad86')]),
    gradient('chrome',[(0,'#fff'),(45,'#f0f4fa'),(48,'#e7eff9'), (100,'#d9e6f6')]),
    gradient('select',[(0,'#f0f9ff'),(100,'#c8e9ff')]),
    '<filter id="halo" x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation="4"/></filter>',
    '<filter id="shadow" x="-25%" y="-40%" width="150%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>',
    '<linearGradient id="gl" x2="0" y2="1"><stop stop-color="white" stop-opacity=".75"/><stop offset="1" stop-color="white" stop-opacity=".08"/></linearGradient>'
])


def save(name, w, h, title, desc, body, defs="", css="", width=None):
    motion = ('<style>@media (prefers-reduced-motion: no-preference){'+css+'}</style>') if css else ''
    # All information is present in the final frame if animation is disabled.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {w} {h}" width="{width or w}" height="{(width or w)*h/w:g}" '
           f'font-family="{UI}" role="img" aria-labelledby="title desc">\n'
           f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>\n'
           f'<defs>{defs}</defs>\n{motion}\n{body}\n</svg>\n')
    if name.startswith("ui-"):
        svg = svg.replace("<svg ", '<svg preserveAspectRatio="none" ', 1)
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / (name + ".svg")).write_text(svg, encoding="utf-8")


def controls(x, y):
    s = f'<g transform="translate({x} {y})">'
    s += path('M0 0H124V16Q124 22 118 22H6Q0 22 0 16Z','#455768',1,'url(#ctl)')
    s += path('M67 0H124V16Q124 22 118 22H67Z','#76382b',1,'url(#close)')
    s += path('M33 0V22M67 0V22','#465561')
    s += path('M1 1H123V16Q123 21 118 21H6Q1 21 1 16ZM34 0V20M68 0V20','white',1,attrs='opacity=".65"')
    for stroke, weight in [('#344656', 4.1), ('white', 2.2)]:
        s += path('M11 15h11 M45 6h11v9H45ZM45 7h11 M90 5l11 11m0-11L90 16',stroke,weight)
    return s + '</g>'


def frame(w, h, label, symbol, on_desktop=False):
    s = ''
    if on_desktop:
        s += rect(1,5,w-2,h-1,'black',radius=8,attrs='filter="url(#shadow)" opacity=".54"')
    s += rect(.5,.5,w-1,h-1,'url(#frame)','#243f54',8,'fill-opacity=".76"' if on_desktop else '')
    s += rect(1.5,1.5,w-3,h-3,'url(#glint)','#eff9ff',7,'stroke-opacity=".8"')
    s += rect(23,9,min(w-190,14+len(label)*9),17,'white',radius=7,attrs='opacity=".84" filter="url(#halo)"')
    s += symbol + text(35,23,label,16,'#05090e') + controls(w-134,.6)
    return s + '\n'


def icon(name,x,y,n):
    box,body=ICONS[name]
    return f'<svg x="{x}" y="{y}" width="{n}" height="{n}" viewBox="{box}">{body}</svg>'


def clock(src):
    # The clock shows the final time of the identity test in Event Viewer.
    dial = src.split('<svg id="clock"',1)[1].split('>',1)[1].split('</svg>',1)[0]
    ticks = ''.join(path(f'M60 11v{2.7 if i%5 else 6}', '#161a1d', .8 if i%5 else 2,
                         attrs=f'transform="rotate({i*6} 60 60)"') for i in range(60))
    for i in range(12):
        a = i*math.pi/6
        ticks += text(round(60+34*math.sin(a),2),round(64-34*math.cos(a),2),i or 12,12,
                      attrs='text-anchor="middle" font-family="Arial, sans-serif"')
    dial = dial.replace('<g id="ticks"></g>',ticks)
    for hand,deg in [('hh',254),('mh',168),('sh',6)]:
        dial = dial.replace(f'id="{hand}"',f'id="{hand}" transform="rotate({deg} 60 60)"')
    dial = dial.replace('stop-color="#fffffff0"','stop-color="#fff" stop-opacity=".94"').replace('stop-color="#ffffff05"','stop-color="#fff" stop-opacity=".02"')
    return '<g transform="translate(823 16) scale(.99)"><circle cx="62" cy="64" r="55" opacity=".38" filter="url(#shadow)"/>'+dial+'</g>'


def console_window():
    s = '<g transform="translate(73 130)">'
    s += frame(484,291,'Command Prompt', icon('cmd',10,7,20),True)
    s += rect(8.5,34.5,467,248,'black','#e9f8ff')+rect(9.5,35.5,465,246,'black','#38485a')
    s += f'<g font-family="{MONO}">'
    prompt = r'C:\Users\Sarvarbek>'
    def console(y,t):
        return text(21,y,t,18,'#e6e6e6',f'textLength="{len(t)*10.84:g}" lengthAdjust="spacingAndGlyphs"')
    s += console(65,r'Microsoft Windows [Version 6.1.7601]')
    s += console(110,prompt)
    css = '@keyframes type{from{opacity:0}to{opacity:1}}\n'
    for i,ch in enumerate('whoami'):
        s += text(round(21+(len(prompt)+i)*10.84,2),110,ch,18,'#e6e6e6',f'class="k{i}"')
        css += f'.k{i}{{animation:type .01s {0.3+i*.14:.2f}s step-end backwards}}\n'
    s += '<g class="result">'
    s += console(140,'Sarvarbek Fazliddinov')+console(166,'M.S. Cybersecurity at Georgia Tech')
    s += console(192,'Incoming Cybersecurity Intern at MISO')+console(218,'Summer 2027')
    s += console(261,prompt)+rect(228,263,10,3,'#eee',attrs='class="blink"')+'</g></g></g>\n'
    css += '.result{animation:type .01s 1.32s step-end backwards}@keyframes blink{50%{opacity:0}}.blink{animation:blink .82s step-end 1.35s 4}'
    return s, css

def sky():
    # Continue the blue sky across the separate shortcut links. Only the tile
    # containing the flag needs the large, original wallpaper.
    west = ['#0341a4','#024cb7','#0261cb','#0278dc','#0393ea','#04a4f2','#06acf6','#04a5f6','#059bf9']
    east = ['#0b5cb8','#147acf','#249fe2','#51c6f1','#65d6f6','#72defa','#58d6fe','#40cafb','#31c3fc']
    stops = [0,13.33,26.67,40,53.33,66.67,80,93.33,100]
    defs = gradient('west',list(zip(stops,west))) + gradient('east',list(zip(stops,east)))
    defs += gradient('fade',[(0,'white/0'),(63,'white'),(100,'white')],'x2="1" y2="0"')
    defs += '<mask id="blend">'+rect(0,0,1000,450,'url(#fade)')+'</mask>'
    defs += '<radialGradient id="sun"><stop stop-color="#dafdff" stop-opacity=".74"/><stop offset="1" stop-color="#9deeff" stop-opacity="0"/></radialGradient>'
    body = rect(0,0,1000,450,'url(#west)')+rect(0,0,1000,450,'url(#east)',attrs='mask="url(#blend)"')
    body += '<ellipse cx="368" cy="370" rx="255" ry="209" fill="url(#sun)"/>'
    body += path('M88 460Q375 331 644 373','white',1.4,attrs='opacity=".42"')
    body += path('M192 450Q404 416 631 312','white',3,attrs='opacity=".28"')
    return defs,body


def desktop(src,wall):
    defs,blue = sky()
    shadow = '<filter id="label" x="-25%" y="-50%" width="150%" height="200%"><feGaussianBlur stdDeviation="1.5"/></filter>'
    for i,(key,label) in enumerate([('resume','Resume'),('folder','Projects'),('git','GitHub'),('card','LinkedIn'),('bin','Recycle Bin')]):
        s = f'<g transform="translate({-120*i} 0)">{blue}</g>'+icon(key,29,13,62)
        if key in ['git','card']:
            s += '<g transform="translate(29 57)">'+rect(0,0,16,16,'white','#768a9d',1)
            s += path('M2 14Q2 5 8 4V2H14V9H11V6Q6 6 3 14Z','#164373',.65,'#3084da')+'</g>'
        s += text(60,96,label,17,'#001630','text-anchor="middle" filter="url(#label)" stroke="#082f4d" stroke-width="3"')
        s += text(60,96,label,17,'white','text-anchor="middle"')
        save('ui-'+key,120,110,label,'Desktop shortcut',s,defs+shadow+GLASS)
    cmd,css = console_window()
    save('ui-console',630,340,'Command Prompt','Sarvarbek Fazliddinov, Georgia Tech, incoming cybersecurity intern at MISO in summer 2027.',
         '<g transform="translate(0 -110)">'+blue+cmd+'</g>',defs+GLASS,css)
    jpeg = base64.b64encode(wall).decode()
    image = f'<image width="1920" height="1200" transform="translate(-290 -40) scale(.45)" xlink:href="data:image/jpeg;base64,{jpeg}"/>'
    css = '@keyframes tick{from{transform:rotate(6deg)}to{transform:rotate(36deg)}}#sh{transform-origin:60px 60px;animation:tick 5s steps(5) forwards}'
    save('ui-clock',400,110,'Event Viewer','The final event in my Active Directory test.',
         '<g transform="translate(-600 0)">'+blue+'</g><g transform="translate(-405 -10) scale(.84)">'+clock(src)+'</g>',defs+GLASS,css)
    fade = gradient('top',[(0,'white/0'),(11,'white'),(100,'white')])
    fade += gradient('left',[(0,'white/0'),(9,'white'),(100,'white')],'x2="1" y2="0"')
    fade += '<mask id="topEdge">'+rect(0,0,370,340,'url(#top)')+'</mask>'
    fade += '<mask id="leftEdge">'+rect(0,0,370,340,'url(#left)')+'</mask>'
    sky_join = '<g transform="translate(-630 -110)">'+blue+'</g>'
    save('ui-wall',370,340,'Interactive desktop','Open the Windows 7 portfolio.',
         sky_join+'<g mask="url(#topEdge)"><g mask="url(#leftEdge)"><g transform="translate(0 -80)">'+image+'</g></g></g>',defs+fade)
    pinned()
    start_menu()


def pinned():
    defs=GLASS+gradient('blue',[(0,'#0e334e'),(2,'#b5eaff'),(5,'#75b8e7'),(44,'#438ed0'),
                              (49,'#2878b6'),(68,'#2169a9'),(98,'#164881'),(100,'#082b52')])
    defs+='<radialGradient id="aura"><stop stop-color="#aceafa" stop-opacity=".95"/><stop offset="1" stop-color="#aeecff" stop-opacity="0"/></radialGradient>'
    for key,label,w in [('orb','Start',120),('web','Full portfolio',90),('explorer','Projects',90),
                        ('games','Games',90),('cmd','Command Prompt',90),('tasks','Task Manager',90),
                        ('log','Event Viewer',90),('mail','Contact',90),('tray','Timeline',250)]:
        s = rect(0,0,w,68,'url(#blue)')
        if key=='orb':
            s+='<ellipse cx="60" cy="56" rx="68" ry="58" fill="url(#aura)"/>'
            s+=icon('orb',4,2,64)+text(68,41,'Start',18,'white','font-weight="bold"')
        elif key=='tray':
            s+=path('M19 36l7-7 7 7Z','#214057',.6,'white')+icon('action',43,20,27)
            s+=path('M80 43v-5m5 5v-9m5 9V30m5 13V26m5 17V22','white',3)+icon('speaker',110,20,26)
            s+=text(181,31,'8:28 AM',18,'white','text-anchor="middle"')
            s+=text(181,54,'9/17/2026',17,'white','text-anchor="middle"')
            s+=rect(231,2,18,65,'url(#gl)','#153e69',attrs='fill-opacity=".55"')
        else:
            if key=='cmd':
                s+=rect(1,2,w-2,65,'url(#ctl)','#193f5f',4,'fill-opacity=".61"')
                s+=rect(2,3,w-4,63,'url(#glint)','#c8edff',3)
            s+=icon(key,21,10,48)
        save('ui-pin-'+key,w,68,label,'Taskbar shortcut',s,defs)


def start_menu():
    # Each row has two separate, keyboard-accessible links. They share a
    # continuous frame at every width, even when rendered as GitHub images.
    defs=GLASS+gradient('panel',[(0,'#315578'),(30,'#21415f'),(93,'#102b44'),(100,'#1b3a57')],'x2="1" y2="0"')
    defs+=gradient('base',[(0,'#345e86'),(100,'#16314b')])
    left=[('explorer','Projects'),('log','Event Viewer'),('tasks','Task Manager'),('cmd','Command Prompt'),
          ('games','Games'),('action','Investigate an alert'),('desk','Open full desktop')]
    right=[('me','Sarvarbek'),('resume','Résumé'),('history','Experience'),('school','Education'),
           ('certs','Certifications'),('tools','Tools'),('contact','Contact')]
    for i,(key,label) in enumerate(left):
        s=rect(0,0,280,52,'url(#panel)')+path('M1 0V52','#061625',2)+path('M3 0V52','#8cb0d3')
        if i==6:
            s+=rect(9,0,270,44,'url(#chrome)','#13283d',4)
            s+=path('M24 13l8 9-8 9Z','#243443',1,'#254867')+text(47,29,label,18,'#142c43')
        else:
            y=7 if not i else 0
            s+=rect(9,y,270,52-y,'white')+path('M9 0V52M279 0V52','#22374a')
            if i==0:
                s+=rect(11,9,266,42,'url(#select)','#74bce8',4)
            s+=icon(key,19,10 if not i else 6,39)+text(70,36 if not i else 32,label,18)
        save('ui-program-'+key,280,52,label,'Start menu program',s,defs)
    for i,(key,label) in enumerate(right):
        s=rect(0,0,220,52,'url(#panel)')+path('M219 0V52','#061625',2)+path('M217 0V52','#789cbc')
        if i==0:
            s+=rect(13,4,46,46,'url(#frame)','#071422',5)+icon(key,17,8,38)
            s+=text(71,34,label,19,'white','font-weight="bold"')
        else:
            if i==1 or i==5:
                s+=path('M11 2H204','#0b1a29')+path('M11 3H204','#476585')
            if i==6:
                s+=rect(11,1,192,42,'url(#base)','#0a1926',4)+rect(12,2,190,40,'url(#glint)','#6288a6',3)
                s+=path('M172 13v20M183 18l6 5-6 5Z','white',1,'white')
            y=29 if i==6 else 33
            s+=text(24,y+1,label,18,'#081423')+text(24,y,label,18,'white')
        save('ui-place-'+key,220,52,label,'Start menu shortcut',s,defs)


def artwork(site):
    src = (site / 'index.html').read_text(encoding='utf-8')
    for name,box,body in re.findall(r'<symbol id="i-([\w-]+)" viewBox="([^"]+)">(.*?)</symbol>',src,re.S):
        ICONS[name] = (box,body.replace(' href="',' xlink:href="'))
    desktop(src,(site/'wallpapers/wall.jpg').read_bytes())
    explorer()
    for name in ['aws','defender','identity','m365','grid','drift']:
        save('folder-'+name,64,64,name,'Project folder',icon('folder',0,0,60)+icon(name,26,25,37),width=36)
    for name,label in [('orb','Portfolio'),('resume','Résumé'),('card','LinkedIn'),('mail','Email')]:
        taskbutton(name,label)


def taskbutton(name,label):
    defs = gradient('blue',[(0,'#132e4c'),(2,'#d2edff'),(5,'#66a8d9'),(46,'#367db5'),
                            (49,'#17598f'),(92,'#115087'),(100,'#043666')])
    defs += gradient('gl',[(0,'white/.6'),(100,'white/0')])
    body = rect(0,0,200,58,'url(#blue)')
    body += rect(.5,1.5,199,56,'none','#112f4c',3)+rect(1.5,2.5,197,54,'none','#b4e0ff',2,'opacity=".6"')
    body += path('M2 3H106L50 56H2Z','none',fill='url(#gl)',attrs='opacity=".37"')
    body += icon(name,23,7,44)
    body += text(81,37,label,21,'#042642')+text(81,36,label,21,'white')
    save('task-'+name,200,58,label,'Taskbar shortcut',body,defs)


def explorer():
    defs = GLASS + gradient('nav',[(0,'#9ee2ff'),(40,'#428be7'),(49,'#0d55c3'),(80,'#2686d4'),(100,'#b1edff')])
    s = frame(880,104,'Projects',icon('explorer',9,7,21))
    for i in range(2):
        x = 30+i*39
        s += f'<g transform="translate({x} 61) scale({1 if not i else -1} 1)" opacity="{1 if not i else .62}">'
        s += '<circle r="17" stroke="#fff" stroke-width="3" fill="#d0d7e2"/><circle r="17" stroke="#426589" fill="url(#nav)"/>'
        s += path('M-9 0L0-8V-3H8V3H0V8Z','#215084',.8,'white')+'</g>'
    s += path('M92 59h10l-5 5Z','#173b60',fill='#173b60')
    for x,w in [(112,533),(655,213)]:
        s += rect(x-.5,42.5,w+2,38,'#fff','#e5f5ff',2)
        s += rect(x+.5,43.5,w,36,'#fff','#617c97',1)
        s += path(f'M{x+1} 45h{w-1}','#d6dbde',2)
    s += icon('folder',119,47,28)
    for x,name in [(170,'Computer'),(304,'Sarvarbek'),(441,'Projects')]:
        s += path(f'M{x-16} 56l5 5-5 5Z','black',1,'black')
        s += text(x,68,name,19,attrs='font-weight="600"' if name=='Projects' else '')
    s += path('M578 59h9l-4.5 5Z','black',fill='black')+path('M601 44V79','#bac6cf')
    s += path('M630 57a8 8 0 1 0 0 9M630 50v8h-8','#3d91ad',2.6)
    s += text(665,68,'Search Projects',17,'#6e7988','font-style="italic"')
    s += '<circle cx="847" cy="59" r="6.5" fill="#cfebff" stroke="#506c84" stroke-width="1.5"/>'
    s += path('M842 64l-7 7','#357fbe',3)
    s += rect(8,89,864,15,'url(#chrome)','#617890')+path('M9 90H871','white')
    save('explorer',880,104,'Projects','Computer, Sarvarbek, Projects. Expand a folder below to see the results.',s,defs)


def viewer():
    run = data('identity-run')
    events=run['early'] + run['late']
    badge = (rect(9,7,19,19,'#f6fbff','#397599',2)+path('M12 11h13m-13 4h13m-13 4h13','#74a5c6',1.5)+
             '<circle cx="23" cy="22" r="6" fill="#0767b1" stroke="white"/>'+text(21.5,26,'i',11,'white','font-weight="bold"'))
    s = frame(880,347,'Event Viewer',badge)
    s += rect(8.5,33.5,863,305,'#fff','#4d647b')
    s += rect(9,34,862,32,'url(#chrome)')
    s += text(23,56,'File',16)+text(82,56,'Action',16)+text(162,56,'View',16)+text(229,56,'Help',16)
    s += rect(9,66,862,39,'#536579')
    s += text(23,92,'Security',20,'white','font-weight="bold"')+text(130,91,'Active Directory lab',17,'white')
    s += text(855,91,run['date']+'  ·  '+run['timezone'],17,'white','text-anchor="end"')
    s += rect(9,105,862,32,'url(#chrome)')
    for x,label in [(23,'Time'),(178,'Source'),(367,'Event')]:
        s += text(x,127,label,17,'#385474')
    s += path('M163 106v30M351 106v30M9 137h862','#beccda')
    # This is a condensed lab replay, not a raw Windows log. The initial run
    # was a dry run, followed by a distinct, administrator-approved request.
    labels = [('Windows', 'Five failed logons from one source', 'error'),
              ('Splunk / Shuffle', 'Dry run reached Shuffle. No accounts changed.', 'info'),
              ('PowerShell', 'Live request held for administrator approval', 'warn'),
              ('Administrator', 'Approved on the domain controller', 'info'),
              ('Active Directory', 'Five accounts disabled and verified', 'ok')]
    css = '@keyframes show{from{opacity:0}to{opacity:1}}'
    for i,(e,(source,message,kind)) in enumerate(zip(events,labels,strict=True)):
        y = 138+i*39
        s += f'<g class="event{i}">'
        if i==4:
            s += rect(10,y,860,38,'url(#select)','#75b6e5',3)
        s += f'<g transform="translate(32 {y+19})">'
        if kind=='warn':
            s += path('M0-11L11 9H-11Z','#a56a05',1,'#ffda49')+text(-2.4,6,'!',15,attrs='font-weight="bold"')
        else:
            col = dict(ok='#348210',info='#247ac0',error='#ce3321')[kind]
            s += f'<circle r="10" fill="{col}" stroke="white"/><circle r="9" fill="url(#gl)" opacity=".49"/>'
            if kind=='info':
                s += text(0,6,'i',17,'white','text-anchor="middle" font-family="serif" font-weight="bold"')
            else:
                s += path('M-4-4L4 4M4-4L-4 4' if kind=='error' else 'M-5 0l4 4 6-8','white',2.5)
        s += '</g>'+text(53,y+26,e['time'],18)+text(178,y+26,source,18)+text(367,y+26,message,18)
        s += '</g>\n'
        css+=f'.event{i}{{animation:show .23s ease-out {i*.78}s backwards}}'
    save('events',880,347,'Event Viewer — password spray lab',run['date']+'. '+
         ' '.join(e['time']+' '+e['text'] for e in events),s,GLASS,css)


def monitor():
    projects=data('projects')
    tests={r['repo']:r for r in data('tests')}
    n=len(projects)
    passed=sum(tests.get(p['repo'],{}).get('result')=='success' for p in projects)
    top=111
    h=top+54*n+44
    badge=rect(10,8,20,17,'#14211d','#485562',1)+path('M11 17h4l2-6 4 10 2-5h5','#61e742',1.6)
    s=frame(880,h,'Windows Task Manager',badge)
    s+=rect(8.5,33.5,863,h-42,'#f0f0f0','#566a7e')
    s+=text(19,56,'File',16)+text(72,56,'Options',16)+text(164,56,'View',16)+text(232,56,'Help',16)
    s+=rect(17,68,846,top+54*n-61,'#fff','#8c9eae')
    s+=rect(18,69,844,top-70,'url(#chrome)')
    for x,label in [(31,'Project'),(340,'Latest run'),(490,'Date'),(644,'Recent runs  →')]:
        s+=text(x,96,label,18,'#304969')
    s+=path('M321 70V110M470 70V110M625 70V110','#b6c4d3')
    s+=text(29,h-17,f'{passed} of {n} passing',16,'#153d5a')
    s+=text(851,h-17,'Main branch    •    Each column is one run, newest on the right',15,'#303943','text-anchor="end"')
    spoken=[]
    for i,p in enumerate(projects):
        record=tests.get(p['repo'],{'result':'no runs'})
        result=record['result']
        when=date.fromisoformat(record['date']).strftime('%d %b %Y') if 'date' in record else '—'
        label={'success':'Passing','failure':'Failing','timed_out':'Timed out'}.get(result,result.replace('_',' ').capitalize())
        y=top+i*54
        s+=path(f'M18 {y}H862','#d5dfeb')
        s+=text(31,y+34,p['label'],19)
        s+=text(340,y+34,label,18,{'success':'#237211','failure':'#b52011'}.get(result,'#61510a'))
        s+=text(490,y+34,when,17)
        # A discrete build history, never interpolated CPU activity.
        s+=rect(644,y+9,203,36,'#001008','#445549')
        for j in range(1,20):
            s+=path(f'M{645+j*10} {y+10}v34','#164525')
        for k in [16,23,30,37]:
            s+=path(f'M645 {y+k}h201','#164525')
        for j,status in enumerate(record.get('history',[] if result=='no runs' else [result])[:20]):
            height,color={'success':(27,'#42f450'),'failure':(9,'#ff6341')}.get(status,(17,'#ffcb3d'))
            s+=rect(836-j*10,y+41-height,7,height,color)
        spoken.append(p['label']+' '+label+' '+when)
    save('tests',880,h,'GitHub Actions on main','. '.join(spoken)+'. Green means passed, red failed, amber other.',s,GLASS)


def panels():
    viewer()
    monitor()


if __name__=='__main__':
    if len(sys.argv)==2:
        artwork(Path(sys.argv[1]))
    panels()
