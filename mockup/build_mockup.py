#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
"""Draws the mock-up in specs.md: two pages in project/, for the design canvas or a
browser. `build_mockup.py ../wallpaper.jpg`: the wallpaper's address, seen from there."""
import sys, os
R=os.path.dirname(os.path.abspath(__file__))+'/project/'
WALL=sys.argv[1]
os.makedirs(R, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paper as pp
_sheet=pp.sheet()
pp.tile(pp.SOFT*_sheet, R+'paper.png'); pp.tile(pp.MENU*_sheet, R+'paper-menu.png')
# One tile pixel is one screen pixel on a screen at 2x, where the mock-up is 3840x2160.
SOFT=f'url(paper.png) 0 0/{pp.N//2}px {pp.N//2}px'
ic=lambda d,s=18,c='currentColor',w=1.6:f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="flex:none">{d}</svg>'
P=dict(
 home='<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>', doc='<path d="M6 3h8l4 4v14H6z"/><path d="M9 12h6M9 16h6"/>',
 down='<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>', music='<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
 pic='<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M4 17l5-5 4 4 3-3 4 4"/><circle cx="16" cy="9" r="1.4"/>', film='<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>',
 trash='<path d="M5 7h14M9 7V4h6v3M7 7l1 13h8l1-13"/>', disk='<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M16.5 12h1"/>',
 back='<path d="M15 5l-7 7 7 7"/>', fwd='<path d="M9 5l7 7-7 7"/>', chev='<path d="M10 7l5 5-5 5"/>', cdown='<path d="M7 10l5 5 5-5"/>',
 grid='<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>',
 rows='<path d="M4 6h16M4 12h16M4 18h16"/>', find='<circle cx="11" cy="11" r="6"/><path d="M16 16l4 4"/>', menu='<path d="M12 5.500v.01M12 12v.01M12 18.500v.01" stroke-width="2.800"/>',
 open='<path d="M13 4h7v7M20 4l-9 9M10 5H4v15h15v-6"/>', copy='<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/>', cut='<circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M7.5 16L17 4M16.5 16L7 4"/>',
 pen='<path d="M4 20l1-4L16 5l3 3L8 19z"/>', wall='<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>', code='<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>', desk='<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8"/>', cook='<path d="M5 10h14v5a5 5 0 01-5 5h-4a5 5 0 01-5-5zM9 4v3M15 4v3M12 3v4"/>',
 vol='<path d="M4 10v4h3l5 4V6L7 10zM16 9a4 4 0 010 6M18.5 6.5a8 8 0 010 11"/>', net='<path d="M3 10a13 13 0 0118 0M6 13.5a8.500 8.500 0 0112 0M9 17a4 4 0 016 0"/>', bat='<rect x="3" y="8" width="16" height="9" rx="2"/><path d="M21.500 11v3M6 11v3M9 11v3M12 11v3"/>', bell='<path d="M6 16V11a6 6 0 0112 0v5l2 2H4zM10 21h4"/>',
 folder='<path d="M3 6h6l2 3h10v10H3z"/>', mouse='<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 7v3"/>', info='<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.500v.01"/>',
 up='<path d="M6 15l6-6 6 6"/>')
EDGE='border:1px solid transparent;background:'+SOFT+' padding-box,linear-gradient(#1b203c,#1b203c) padding-box,linear-gradient(222deg,#b4c2fb 0%,#5b679f 16%,#333a64 48%,#262b4d 100%) border-box;border-radius:12px;box-shadow:-3px 5px 12px rgba(4,5,16,.42),-18px 32px 72px rgba(4,5,16,.58)'
def gadgets(dim=False):
    b='width:26px;height:26px;padding:0;border:0;background:transparent;display:grid;place-items:center;border-radius:13px'
    a='#8d98c4' if dim else '#c9d3fb'; lamp='#7d86b0' if dim else '#ffbe6b'
    return f'''<div style="display:flex;gap:4px">
<button aria-label="Minimise" style="{b}"><svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16"><path d="M11.200 1.700A6.800 6.800 0 1 0 14.600 11 5.700 5.700 0 0 1 11.200 1.700z" fill="{a}"/></svg></button>
<button aria-label="Maximise" style="{b}"><svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="none" stroke="{a}" stroke-width="1.500"/><path d="M8 2a6 6 0 0 1 0 12z" fill="{a}"/></svg></button>
<button aria-label="Close" style="{b}"><svg aria-hidden="true" width="17" height="17" viewBox="0 0 16 16" style="border-radius:9px;box-shadow:{'none' if dim else '0 0 10px rgba(255,178,90,.55)'}"><circle cx="8" cy="8" r="7" fill="{lamp}"/><path d="M5.700 5.700l4.600 4.600M10.300 5.700l-4.600 4.600" stroke="#3a2412" stroke-width="1.500" stroke-linecap="round"/></svg></button>
</div>'''
BTN='height:34px;padding:0 18px;border-radius:7px;font:500 14px \'IBM Plex Sans\',sans-serif;color:#e8ebfb;border:1px solid transparent;background:linear-gradient(#2d3459,#262c4e) padding-box,linear-gradient(200deg,#7f8cc8,#3c4474 45%,#333a64) border-box'
AMB='height:34px;padding:0 20px;border-radius:7px;font:600 14px \'IBM Plex Sans\',sans-serif;color:#2b1a0a;border:1px solid transparent;background:linear-gradient(#ffcb82,#f7ae57) padding-box,linear-gradient(200deg,#fff0cf,#e79a45) border-box;box-shadow:0 0 22px rgba(255,176,88,.28)'
TOOL='width:32px;height:32px;padding:0;border:0;border-radius:7px;background:transparent;color:#c3cbef;display:grid;place-items:center'

def folder(name,g):
    return f'''<button style="background:transparent;border:0;padding:10px 4px;border-radius:10px;color:#e8ebfb;font:14px 'IBM Plex Sans',sans-serif;display:flex;flex-direction:column;align-items:center;gap:9px">
<svg aria-hidden="true" width="80" height="66" viewBox="0 0 80 66"><defs><linearGradient id="f{g}a" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7484c8"/><stop offset=".55" stop-color="#4a5794"/><stop offset="1" stop-color="#374176"/></linearGradient><linearGradient id="f{g}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd596"/><stop offset="1" stop-color="#f09a45"/></linearGradient></defs>
<path d="M5 12a5 5 0 0 1 5-5h18l7 7h35a5 5 0 0 1 5 5v36H5z" fill="#2c3462"/><path d="M9 17h62v12H9z" fill="url(#f{g}b)"/><path d="M3 26a4 4 0 0 1 4-4h66a4 4 0 0 1 4 4l-2 32a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5z" fill="url(#f{g}a)"/><path d="M7 22.700h66a3.300 3.300 0 0 1 3.300 3.300" fill="none" stroke="#c6d1ff" stroke-width="1.300" stroke-linecap="round"/>
<g transform="translate(28.500 31) scale(.96)" fill="none" stroke="#dfe6ff" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" opacity=".88">{P[g]}</g></svg><span>{name}</span></button>'''
def sheet(name,inner,sel=False,w=54):
    lab=f'<span style="background:#ffbe6b;color:#2b1a0a;font-weight:500;padding:1px 8px;border-radius:5px">{name}</span>' if sel else f'<span>{name}</span>'
    bg='rgba(255,190,107,.13);box-shadow:inset 0 0 0 1px rgba(255,190,107,.5)' if sel else 'transparent'
    return f'''<button style="background:{bg};border:0;padding:10px 4px;border-radius:10px;color:#e8ebfb;font:14px 'IBM Plex Sans',sans-serif;display:flex;flex-direction:column;align-items:center;gap:9px">
<span style="height:66px;display:grid;place-items:center">{inner}</span>{lab}</button>'''
def paper(kind):
    body={'doc':'<path d="M12 26h30M12 33h30M12 40h22" stroke="#8d9ad6" stroke-width="2"/><path d="M12 18h16" stroke="#ffbe6b" stroke-width="3"/>',
     'md':'<path d="M13 43V28l7 8 7-8v15M37 28v14M32.500 37.500l4.500 5 4.500-5" stroke="#b7c4ff" stroke-width="2.600" fill="none"/>',
     'csv':'<path d="M11 24h32M11 32h32M11 40h32M11 48h32M22 24v24M33 24v24" stroke="#a9c77b" stroke-width="1.700"/>',
     'col':'<rect x="11" y="24" width="10" height="24" rx="2" fill="#7484c8"/><rect x="22" y="24" width="10" height="24" rx="2" fill="#b07aa8"/><rect x="33" y="24" width="10" height="24" rx="2" fill="#ffbe6b"/>'}[kind]
    return f'<svg aria-hidden="true" width="54" height="66" viewBox="0 0 54 66"><path d="M4 7a5 5 0 0 1 5-5h26l15 15v42a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z" fill="#2b3360"/><path d="M9 2.700h26L49.300 17v42" fill="none" stroke="#a9b8f5" stroke-width="1.300"/><path d="M35 2v10a5 5 0 0 0 5 5h10z" fill="#5a68ab"/><g stroke-linecap="round" fill="none">{body}</g></svg>'
def thumb(pos,scale):
    return f'<span style="display:block;width:96px;height:62px;border-radius:5px;overflow:hidden;position:relative;box-shadow:0 0 0 1px #8a97d0,-3px 5px 10px rgba(4,5,16,.5)"><img src="{WALL}" alt="" style="position:absolute;width:{scale}px;{pos}"></span>'
grid=''.join([folder('Desktop','desk'),folder('Documents','doc'),folder('Downloads','down'),folder('Music','music'),folder('Pictures','pic'),
 folder('Videos','film'),sheet('hymettus.jpg',thumb('left:-60px;top:-66px',230)),sheet('athens.jpg',thumb('left:0;top:0',110),True),folder('Projects','code'),folder('Recipes','cook'),
 sheet('Καλά Χριστούγεννα.odt',paper('doc')),sheet('acropolis.jpg',thumb('left:-385px;top:-198px',500)),sheet('notes.md',paper('md')),sheet('stars.csv',paper('csv')),sheet('night.colors',paper('col'))])
def place(n,i,on=False):
    st='background:rgba(255,190,107,.15);color:#ffd9a3' if on else 'background:transparent;color:#ced5f3'
    return f'<button style="{st};border:0;border-radius:7px;height:32px;padding:0 10px;display:flex;align-items:center;gap:10px;font:14px \'IBM Plex Sans\',sans-serif;text-align:left">{ic(P[i],17)}{n}</button>'
sec=lambda n:f'<div style="font-size:12px;color:#9ba5cc;padding:14px 10px 5px">{n}</div>'
dolphin=f'''<section aria-label="Files" style="position:absolute;left:70px;top:60px;width:1010px;height:646px;display:flex;flex-direction:column;overflow:hidden;{EDGE}">
<header style="height:52px;box-sizing:border-box;flex:none;display:flex;align-items:center;gap:6px;padding:0 12px 0 14px;background:{SOFT},linear-gradient(#252b50,#1f2445)">
<button aria-label="Back" style="{TOOL}">{ic(P['back'])}</button><button aria-label="Forward" style="{TOOL};color:#6f79a6">{ic(P['fwd'])}</button>
<nav aria-label="Location" style="flex:1;height:34px;margin:0 8px;border-radius:7px;background:#12162c;box-shadow:inset 0 1px 3px rgba(4,5,16,.6),0 0 0 1px #333a64;display:flex;align-items:center;gap:4px;padding:0 12px;font-size:14px;color:#aeb8de">{ic(P['home'],16,'#ffbe6b')}<span style="padding-left:4px">Home</span>{ic(P['chev'],14)}<span style="color:#e8ebfb;font-weight:500">Athens</span></nav>
<button aria-label="Search" style="{TOOL}">{ic(P['find'])}</button><button aria-label="Icons" style="{TOOL};background:#343c68;color:#ffbe6b">{ic(P['grid'])}</button><button aria-label="Details" style="{TOOL}">{ic(P['rows'])}</button><button aria-label="Menu" style="{TOOL}">{ic(P['menu'])}</button>
<div style="width:10px"></div>{gadgets()}</header>
<div style="flex:1;display:flex;min-height:0">
<aside style="width:186px;flex:none;padding:2px 10px;display:flex;flex-direction:column;gap:1px;border-right:1px solid #2a3056">{sec('Places')}{place('Home','home',True)}{place('Documents','doc')}{place('Downloads','down')}{place('Music','music')}{place('Pictures','pic')}{place('Trash','trash')}{sec('Devices')}{place('System','disk')}{place('Archive','disk')}</aside>
<div style="flex:1;background:#141830;display:flex;flex-direction:column;min-width:0"><div style="flex:1;padding:16px 14px;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));grid-auto-rows:122px;gap:16px 6px;position:relative">{grid}</div></div></div>
<footer style="height:32px;flex:none;display:flex;align-items:center;gap:12px;padding:0 16px;font-size:13px;color:#a6b0d6;border-top:1px solid #2a3056"><span>athens.jpg, 3840 × 2160</span><span style="flex:1"></span><span>412 GiB free</span><span style="width:120px;height:5px;border-radius:3px;background:#12162c;overflow:hidden"><span style="display:block;width:58%;height:5px;border-radius:3px;background:#7f90dc"></span></span></footer></section>'''
def mi(n,i,k='',hot=False,arrow=False):
    st='background:linear-gradient(90deg,#ffc67a,#f7b060);color:#2b1a0a;font-weight:500' if hot else 'background:transparent;color:#e2e6fa'
    r=ic(P['chev'],14) if arrow else f'<span style="font-size:13px;color:{"#5a3a18" if hot else "#9ba5cc"}">{k}</span>'
    return f'<button style="{st};border:0;border-radius:6px;height:32px;padding:0 10px;display:flex;align-items:center;gap:11px;font-family:\'IBM Plex Sans\',sans-serif;font-size:14px;text-align:left;width:100%">{ic(P[i],16)}<span style="flex:1">{n}</span>{r}</button>'
rule='<div style="height:1px;background:#333a64;margin:5px 8px"></div>'
menu=f'''<div aria-label="File menu" style="position:absolute;left:776px;top:322px;width:262px;padding:6px;box-sizing:border-box;{EDGE.replace('border-radius:12px','border-radius:10px').replace('paper.png','paper-menu.png')}">
{mi('Open','open','Enter')}{mi('Open with','wall','',False,True)}{rule}{mi('Set as wallpaper','pic','',True)}{rule}{mi('Cut','cut','Ctrl+X')}{mi('Copy','copy','Ctrl+C')}{mi('Rename','pen','F2')}{mi('Move to Trash','trash','Del')}</div>'''
def row(l,c): return f'<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:34px"><span>{l}</span>{c}</div>'
def switch(l,on): 
    k=f'background:linear-gradient(#ffcb82,#f2a64e);box-shadow:0 0 16px rgba(255,176,88,.35)' if on else 'background:#12162c;box-shadow:inset 0 0 0 1px #4a5488'
    kn=f'right:3px;background:#fff6e6' if on else 'left:3px;background:#a6b0d6'
    return f'<button aria-label="{l}" aria-pressed="{"true" if on else "false"}" style="position:relative;width:44px;height:24px;border:0;border-radius:12px;{k}"><span style="position:absolute;top:3px;width:18px;height:18px;border-radius:9px;{kn}"></span></button>'
def cat(n,i,on=False):
    st='background:rgba(255,190,107,.15);color:#ffd9a3' if on else 'background:transparent;color:#c3cbef'
    return f'<button style="{st};border:0;border-radius:8px;height:66px;padding:0 4px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font:13px \'IBM Plex Sans\',sans-serif">{ic(P[i],22)}{n}</button>'
def form(l,c,dim=False):
    return f'<div style="display:grid;grid-template-columns:112px minmax(0,1fr);gap:14px;align-items:center;min-height:34px"><span style="text-align:right;color:{"#7f89b3" if dim else "#b3bde2"}">{l}</span>{c}</div>'
combo=lambda t:f'<button style="{BTN};width:100%;padding:0 10px 0 14px;display:flex;align-items:center;justify-content:space-between;font-weight:400">{t} {ic(P["cdown"],16)}</button>'
chk=lambda t,on:f'<label style="display:flex;gap:9px;align-items:center;min-height:26px"><input type="checkbox" {"checked" if on else ""} style="color-scheme:dark;accent-color:#ffbe6b;width:17px;height:17px;margin:0">{t}</label>'
slider='<span style="position:relative;width:100%;height:20px;display:block"><span style="position:absolute;left:0;right:0;top:8px;height:4px;border-radius:2px;background:#12162c;box-shadow:0 0 0 1px #333a64"></span><span style="position:absolute;left:0;width:62%;top:8px;height:4px;border-radius:2px;background:linear-gradient(90deg,#b87a45,#ffbe6b)"></span><span style="position:absolute;left:calc(62% - 9px);top:1px;width:18px;height:18px;border-radius:9px;background:linear-gradient(210deg,#fff,#c3cdf5);box-shadow:-1px 2px 5px rgba(4,5,16,.6)"></span></span>'
spin=f'<button disabled style="width:104px;height:34px;padding:0 10px 0 14px;border-radius:7px;border:1px solid #2a3056;background:#1b203c;color:#7f89b3;font:14px \'IBM Plex Sans\',sans-serif;display:flex;align-items:center;justify-content:space-between">21:00 {ic(P["cdown"],14)}</button>'
dialog=f'''<section aria-label="Desktop and Wallpaper" style="position:absolute;left:1126px;top:60px;width:536px;overflow:hidden;font-size:14px;{EDGE}">
<header style="height:42px;display:flex;align-items:center;padding:0 12px 0 18px;background:{SOFT},linear-gradient(#252b50,#1f2445)"><span style="flex:1;font-weight:600;color:#b3bde2">Desktop and Wallpaper</span>{gadgets(True)}</header>
<div style="display:flex;border-top:1px solid #2a3056;border-bottom:1px solid #2a3056">
<nav aria-label="Categories" style="width:118px;box-sizing:border-box;flex:none;padding:10px 8px;display:flex;flex-direction:column;gap:3px;background:#141830;border-right:1px solid #2a3056">{cat('Wallpaper','pic',True)}{cat('Icons','grid')}{cat('Location','folder')}{cat('Mouse Actions','mouse')}{cat('About','info')}</nav>
<div style="flex:1;min-width:0;padding:14px 22px 14px 12px;display:flex;flex-direction:column;gap:8px">
{form('Layout:',combo('Folder View'))}
{form('Wallpaper type:',combo('Moonlight'))}
<div style="height:1px;background:#2a3056;margin:4px 0 4px 10px"></div>
{form('Sky over:',combo('Athens, Greece'))}
{form('Real time:',f'<span style="display:flex;align-items:center;gap:12px">{switch("Real time",True)}<span style="font-size:13px;color:#9ba5cc">Stars and moon as they are now</span></span>')}
{form('Always at:',spin,True)}
{form('Milky Way:',slider)}
{form('Show:',f'<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 10px;padding:4px 0">{chk("Planets",True)}{chk("City lights",True)}{chk("Clouds",True)}{chk("Constellations",False)}</div>')}
</div></div>
<div style="display:flex;justify-content:flex-end;gap:10px;padding:12px 16px"><button style="{AMB}">OK</button><button style="{BTN}">Apply</button><button style="{BTN}">Cancel</button></div></section>'''
c=lambda col,t:f'<span style="color:{col}">{t}</span>'
G,B,A,V,K='#a9c77b','#93a8ff','#ffbe6b','#d79bd0','#8791bd'
def kv(k,v,n): return f'{c(B,k.ljust(9))} {c(K,"=")} {c(A,v)}   {c(K,"# "+n)}'
PS=f'{c(G,"athens")} {c(B,"~/moonlight")} {c(A,"❯")} '
sw=''.join(f'<span style="display:inline-block;width:34px;height:16px;background:{x}"></span>' for x in ['#2b3360','#ff857c','#a9c77b','#ffbe6b','#93a8ff','#d79bd0','#7fcfd6','#e8ebfb'])
term=f'''<section aria-label="Terminal" style="position:absolute;left:690px;top:640px;width:680px;height:352px;display:flex;flex-direction:column;overflow:hidden;{EDGE}">
<header style="height:38px;flex:none;display:flex;align-items:center;padding:0 10px 0 16px;background:{SOFT},#1b203c;font-size:14px;color:#a6b0d6"><span style="flex:1">moonlight: Terminal</span>{gadgets(True)}</header>
<pre style="margin:0;flex:1;background:#0d1022;padding:14px 18px;font:14px/21px 'IBM Plex Mono',monospace;color:#d5dbf6">{PS}cat night.colors
{c(V,"[Moonlight]")}
{kv("night","#141830","behind everything you read")}
{kv("dusk","#1b203c","windows")}
{kv("moon","#b4c2fb","edges, from the upper right")}
{kv("lamp","#ffbe6b","only what is chosen or alive")}
{kv("ink","#e8ebfb","text, 14:1 on night")}

{PS}palette
<span style="display:inline-block;border-radius:4px;overflow:hidden;line-height:0;margin-top:4px">{sw}</span>

{PS}<span style="display:inline-block;width:9px;height:18px;background:#ffbe6b;vertical-align:-4px;box-shadow:0 0 10px rgba(255,190,107,.6)"></span></pre></section>'''
app={'Files':'<path d="M4 10a3 3 0 0 1 3-3h7l4 4h11a3 3 0 0 1 3 3v13a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z" fill="#303a6e"/><path d="M7 13h22v6H7z" fill="#ffbe6b"/><path d="M3 18a2 2 0 0 1 2-2h26a2 2 0 0 1 2 2l-1 10a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z" fill="#6474b8"/><path d="M5 16.500h26" stroke="#c6d1ff"/>',
 'Terminal':'<rect x="3" y="5" width="30" height="26" rx="6" fill="#0d1022"/><path d="M9 5.500h18a5.500 5.500 0 0 1 5.500 5.500v14" fill="none" stroke="#a9b8f5"/><path d="M10 14l5 4-5 4" fill="none" stroke="#ffbe6b" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round"/><path d="M18 23h8" stroke="#c9d3fb" stroke-width="2.400" stroke-linecap="round"/>',
 'Settings':'<circle cx="18" cy="18" r="14" fill="#4a5794"/><path d="M18 4a14 14 0 0 1 0 28z" fill="#ffbe6b"/><path d="M18 4a14 14 0 0 1 14 14" fill="none" stroke="#fff0cf"/><circle cx="18" cy="18" r="5" fill="#1b203c"/>',
 'Web':'<circle cx="18" cy="18" r="14" fill="#38508f"/><path d="M4 18h28M18 4c-9 9-9 19 0 28M18 4c9 9 9 19 0 28" fill="none" stroke="#b7c7ff" stroke-width="1.600"/>',
 'Music':'<rect x="4" y="4" width="28" height="28" rx="8" fill="#83508a"/><path d="M12 4.500h12a7.500 7.500 0 0 1 7.500 7.500v12" fill="none" stroke="#e6b8e4"/><path d="M14 24V13l10-2v11" fill="none" stroke="#fff" stroke-width="2.200"/><circle cx="12" cy="24" r="2.800" fill="#fff"/><circle cx="22" cy="22" r="2.800" fill="#fff"/>'}
def task(n,state):
    bg='rgba(120,138,214,.22)' if state==2 else 'transparent'
    l='' if state==0 else f'<span style="position:absolute;bottom:2px;left:50%;margin-left:{-9 if state==2 else -3}px;width:{18 if state==2 else 6}px;height:3px;border-radius:2px;background:{"#ffbe6b;box-shadow:0 0 10px 1px rgba(255,180,92,.8)" if state==2 else "#93a0d6"}"></span>'
    return f'<button aria-label="{n}" style="position:relative;width:46px;height:44px;padding:0;border:0;border-radius:9px;background:{bg};display:grid;place-items:center"><svg aria-hidden="true" width="31" height="31" viewBox="0 0 36 36" style="margin-top:-4px">{app[n]}</svg>{l}</button>'
def panel(run):
    t=''.join(f'<button aria-label="{n}" style="width:32px;height:36px;padding:0;border:0;background:transparent;color:#d5dbf6;display:grid;place-items:center">{ic(P[i],18)}</button>' for n,i in (('More','up'),('Notifications','bell'),('Volume','vol'),('Network','net'),('Battery','bat')))
    s=(2,1,0,0,0) if run else (0,)*5
    return f'''<div aria-label="Panel" style="position:absolute;left:12px;right:12px;bottom:12px;height:54px;box-sizing:border-box;display:flex;align-items:center;gap:4px;padding:0 8px;border:1px solid transparent;border-radius:14px;background:{SOFT} padding-box,linear-gradient(rgba(24,28,56,.93),rgba(18,21,44,.93)) padding-box,linear-gradient(262deg,#b4c2fb,#5b679f 18%,#30375f 60%,#282d50) border-box;box-shadow:-6px 10px 30px rgba(4,5,16,.5)">
<button aria-label="Launcher" style="width:46px;height:44px;padding:0;border:0;border-radius:9px;background:transparent;display:grid;place-items:center"><svg aria-hidden="true" width="30" height="30" viewBox="0 0 36 36"><path d="M24 5A14 14 0 1 0 32 23 11.500 11.500 0 0 1 24 5z" fill="#dfe6ff"/><circle cx="30" cy="11.500" r="2.200" fill="#ffbe6b"/></svg></button>
<span style="width:1px;height:26px;background:#3c4474;margin:0 6px"></span>{''.join(task(n,q) for n,q in zip(('Files','Terminal','Settings','Web','Music'),s))}
<span style="flex:1"></span>{t}<span style="width:1px;height:26px;background:#3c4474;margin:0 10px"></span>
<div style="text-align:right;padding-right:10px;line-height:1.15"><div style="font-size:17px;font-weight:600;font-variant-numeric:tabular-nums">21:00</div><div style="font-size:12.500px;color:#b3bde2">Thu 24 Dec</div></div></div>'''
def page(title,body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;display=swap">
<style>
body{{margin:0}}
a{{color:#93a8ff}}a:hover{{color:#ffbe6b}}
</style>
</helmet>
<div style="position:relative;width:1920px;height:1080px;overflow:hidden;background:#0d1230;color:#e8ebfb;font-family:'IBM Plex Sans',sans-serif">
<img src="{WALL}" alt="Athens at night: the full moon, Orion rising beside the lit Acropolis, a chapel and cypresses on the near hill" style="position:absolute;left:0;top:0;width:1920px;height:1080px">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1920,"height":1080}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open(R+'Main.dc.html','w').write(page('Desktop at work',dolphin+term+dialog+menu+panel(True)))
open(R+'Quiet.dc.html','w').write(page('Desktop at rest',panel(False)))
