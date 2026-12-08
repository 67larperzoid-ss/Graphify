"""Code-drawn panels (graph, recap wall, credits, end card). Each returns (html, tweens) with local times starting at `st`."""
X0, Y0, SX, SY = 260, 845, 125, 100
def gx(v): return X0 + SX * v
def gy(v): return Y0 - SY * v
CORNERS = [(0, 0), (6, 0), (0, 5), (3, 3)]

def sprite(i, name, x, y, size, extra=''):
    return (f'<img id="{i}" class="sprite" src="assets/panels/ref_{name}.png" alt="{name}" '
            f'style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{extra}">')

def graph_svg(i, fill=False, dots=False, lines_id=True):
    grid = ''.join(f'<line x1="{gx(k)}" y1="{gy(0)}" x2="{gx(k)}" y2="{gy(7)}" class="g"/>' for k in range(1, 9)) + \
           ''.join(f'<line x1="{gx(0)}" y1="{gy(k)}" x2="{gx(8.5)}" y2="{gy(k)}" class="g"/>' for k in range(1, 8))
    ticks = ''.join(f'<text x="{gx(k)}" y="{gy(0)+42}" class="tk">{k}</text>' for k in range(1, 9)) + \
            ''.join(f'<text x="{gx(0)-30}" y="{gy(k)+10}" class="tk">{k}</text>' for k in range(1, 8))
    poly = f'<polygon id="{i}-region" points="{gx(0)},{gy(0)} {gx(6)},{gy(0)} {gx(3)},{gy(3)} {gx(0)},{gy(5)}" fill="#9ee6c4" opacity="{1 if fill else 0}"/>'
    l1 = f'<line id="{i}-cal" x1="{gx(0)}" y1="{gy(5)}" x2="{gx(7.5)}" y2="{gy(0)}" stroke="#f08a24" stroke-width="10" stroke-linecap="round"/>'
    l2 = f'<line id="{i}-srv" x1="{gx(0)}" y1="{gy(6)}" x2="{gx(6)}" y2="{gy(0)}" stroke="#2f7ed8" stroke-width="10" stroke-linecap="round"/>'
    d = ''
    if dots:
        d = ''.join(f'<circle id="{i}-d{k}" cx="{gx(a)}" cy="{gy(b)}" r="{26 if (a,b)==(3,3) else 18}" fill="#3b2a1e" stroke="#fffaf0" stroke-width="5"/>'
                    for k, (a, b) in enumerate(CORNERS))
    axes = (f'<line x1="{gx(0)}" y1="{gy(0)}" x2="{gx(8.6)}" y2="{gy(0)}" class="ax"/><line x1="{gx(0)}" y1="{gy(0)}" x2="{gx(0)}" y2="{gy(7.3)}" class="ax"/>'
            f'<text x="{gx(8.6)+10}" y="{gy(0)+12}" class="axl">x</text><text x="{gx(0)-12}" y="{gy(7.3)-14}" class="axl">y</text>')
    return (f'<svg class="graph" width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'<style>.g{{stroke:#e8d9bc;stroke-width:2}}.ax{{stroke:#3b2a1e;stroke-width:6;stroke-linecap:round}}'
            f'.tk{{font:700 30px Inter,sans-serif;fill:#7a6650;text-anchor:middle}}.axl{{font:900 44px Inter,sans-serif;fill:#3b2a1e}}</style>'
            f'{grid}{poly}{axes}{ticks}{l1}{l2}{d}</svg>')

RATIO = {}  # panel length ratio after re-timing to the recorded voices

def panel(n, i, st, d):
    """Return (inner_html, tweens) or None if panel n is not custom."""
    tw = []; r = RATIO.get(n, 1.0)
    if n == 39:
        h = graph_svg(i) + sprite(f'{i}-calc', 'calc', 1440, 420, 400)
        tw += [f'tl.fromTo("#{i}-cal",{{attr:{{x2:{gx(0)},y2:{gy(5)}}}}},{{attr:{{x2:{gx(7.5)},y2:{gy(0)}}},duration:1.6,ease:"power1.inOut"}},{st+1.0*r});',
               f'tl.fromTo("#{i}-srv",{{attr:{{x2:{gx(0)},y2:{gy(6)}}}}},{{attr:{{x2:{gx(6)},y2:{gy(0)}}},duration:1.6,ease:"power1.inOut"}},{st+4.0*r});',
               f'tl.fromTo("#{i}-calc",{{y:0}},{{y:-18,duration:0.4,yoyo:true,repeat:5,ease:"sine.inOut"}},{st+0.5});']
        return h, tw
    if n == 40:
        h = graph_svg(i, fill=True, dots=True) + sprite(f'{i}-beat', 'beat', gx(0.6), gy(1.9), 230)
        tw += [f'tl.fromTo("#{i}-region",{{opacity:0}},{{opacity:1,duration:1.0,ease:"power2.out"}},{st+1.0});']
        tw += [f'tl.fromTo("#{i}-d{k}",{{attr:{{r:0}}}},{{attr:{{r:{26 if k==3 else 18}}},duration:0.35,ease:"back.out(2)"}},{st+5.0*r+0.3*k});' for k in range(4)]
        return h, tw
    if n == 41:
        h = graph_svg(i, fill=True, dots=True) + sprite(f'{i}-calc', 'calc', gx(0) - 110, gy(0) - 230, 220)
        times = [2.0 * r, 3.5 * r, 5.0 * r, 6.5 * r]
        for k, (a, b) in enumerate(CORNERS):
            tx, ty = gx(a) - gx(0), gy(b) - gy(0)
            tw.append(f'tl.to("#{i}-calc",{{x:{tx},y:{ty},duration:0.45,ease:"power2.inOut"}},{st+times[k]-0.5});')
            tw.append(f'tl.fromTo("#{i}-d{k}",{{attr:{{fill:"#3b2a1e"}}}},{{attr:{{fill:"{ "#f4b400" if k==3 else "#2a9d8f"}"}},duration:0.2}},{st+times[k]});')
        tw.insert(0, f'tl.set("#{i}-calc",{{x:0,y:0}},{st});')
        return h, tw
    if n == 42:
        confetti = ''.join(f'<rect id="{i}-cf{k}" x="{200+k*85}" y="-40" width="22" height="34" rx="4" fill="{["#ff6b6b","#ffd93d","#6bcB77","#4d96ff","#f08a24"][k%5]}"/>' for k in range(19))
        trophy = (f'<g id="{i}-trophy" transform="translate({gx(3)},{gy(3)})"><path d="M-60,-120 H60 V-60 C60,-10 30,10 0,10 C-30,10 -60,-10 -60,-60 Z" fill="#f4b400" stroke="#3b2a1e" stroke-width="6"/>'
                  f'<rect x="-14" y="10" width="28" height="40" fill="#f4b400" stroke="#3b2a1e" stroke-width="6"/><rect x="-50" y="50" width="100" height="22" rx="6" fill="#3b2a1e"/></g>')
        h = (graph_svg(i, fill=True, dots=False).replace('</svg>', trophy + '</svg>') +
             f'<svg class="graph" width="1920" height="1080" viewBox="0 0 1920 1080">{confetti}</svg>' +
             sprite(f'{i}-beat', 'beat', 1350, 520, 300) + sprite(f'{i}-lolo', 'lolo', 1580, 470, 340))
        tw += [f'tl.fromTo("#{i}-trophy",{{scale:0,transformOrigin:"50% 100%"}},{{scale:1.6,duration:0.6,ease:"back.out(2.5)"}},{st+0.4});']
        tw += [f'tl.fromTo("#{i}-cf{k}",{{y:0,rotation:0}},{{y:{1150+(k*37)%200},rotation:{(k*67)%360},duration:{3.5+(k%4)*0.6},ease:"none"}},{st+0.5+(k%5)*0.15});' for k in range(19)]
        tw += [f'tl.fromTo("#{i}-beat",{{y:0}},{{y:-30,duration:0.3,yoyo:true,repeat:7,ease:"sine.out"}},{st+0.6});',
               f'tl.fromTo("#{i}-lolo",{{y:0}},{{y:-20,duration:0.35,yoyo:true,repeat:5,ease:"sine.out"}},{st+0.9});']
        return h, tw
    if n in (44, 45):
        card = lambda k, inner: (f'<div id="{i}-k{k}" class="rcard" style="left:{120+k*580}px;top:170px;">{inner}</div>')
        mini = graph_svg(f'{i}-g', fill=True, dots=True).replace('width="1920" height="1080"', 'width="520" height="292"')
        h = (card(0, '<img src="assets/panels/P17.png" alt="spiral">') + card(1, '<img src="assets/panels/P21.png" alt="ECG">') +
             card(2, f'<div class="minig">{mini}</div>'))
        if n == 44:
            h += sprite(f'{i}-beat', 'beat', 240, 560, 360)
            tw += [f'tl.fromTo("#{i}-k0",{{scale:1}},{{scale:1.08,duration:0.4,ease:"back.out(2)"}},{st+3.0*r});']
        else:
            h += sprite(f'{i}-calc', 'calc', 790, 560, 360) + sprite(f'{i}-lolo', 'lolo', 1380, 540, 400)
            tw += [f'tl.fromTo("#{i}-k1",{{scale:1}},{{scale:1.08,duration:0.4,ease:"back.out(2)"}},{st+0.5});',
                   f'tl.fromTo("#{i}-k1",{{scale:1.08}},{{scale:1,duration:0.4}},{st+3.2*r});',
                   f'tl.fromTo("#{i}-k2",{{scale:1}},{{scale:1.08,duration:0.4,ease:"back.out(2)"}},{st+3.5*r});']
        return h, tw
    if n == 33:
        h = f'<img id="{i}-z" src="assets/panels/P34.png" alt="egg" style="position:absolute;left:0;top:0;width:1920px;height:1080px;">'
        tw += [f'tl.fromTo("#{i}-z",{{scale:1.55,xPercent:-14,yPercent:-4,transformOrigin:"70% 60%"}},{{scale:1.65,xPercent:-15,yPercent:-4,duration:{d},ease:"sine.inOut"}},{st});']
        return h, tw
    if n == 37:
        h = ('<div class="flat" style="background:#f2c14e"></div>'
             '<div style="position:absolute;left:360px;top:40px;width:1200px;height:200px;background:#fffaf0;border:6px solid #3b2a1e;border-radius:30px;"></div>'
             '<div style="position:absolute;left:610px;top:860px;width:700px;height:150px;border-radius:50%;background:#fff3c4;"></div>'
             + sprite(f'{i}-calc', 'calc', 710, 360, 520))
        tw += [f'tl.fromTo("#{i}-calc",{{y:40,rotation:-4}},{{y:0,rotation:4,duration:0.5,yoyo:true,repeat:{int(d/0.5)-1},ease:"sine.inOut"}},{st});']
        return h, tw
    if n == 38:
        h = f'<img id="{i}-z" src="assets/panels/P36.png" alt="board" style="position:absolute;left:0;top:0;width:1920px;height:1080px;">'
        tw += [f'tl.fromTo("#{i}-z",{{scale:1.12,x:60}},{{scale:1.12,x:-60,duration:{d},ease:"sine.inOut"}},{st});']
        return h, tw
    if n == 47:
        zs = ''.join(f'<div id="{i}-zz{k}" style="position:absolute;left:{190+k*40}px;top:{430-k*60}px;font:900 {54+k*14}px Nunito,sans-serif;color:#fffaf0;-webkit-text-stroke:2px #3b2a1e;opacity:0">z</div>' for k in range(3))
        h = (f'<img id="{i}-bg" src="assets/panels/P19.png" alt="night" style="position:absolute;left:0;top:0;width:1920px;height:1080px;">'
             + sprite(f'{i}-calc', 'calc', 0, 500, 230, 'transform-origin:50% 100%;') + zs)
        tw += [f'tl.fromTo("#{i}-bg",{{scale:1.0}},{{scale:1.06,duration:{d},ease:"sine.inOut"}},{st});',
               f'tl.fromTo("#{i}-calc",{{rotation:-6}},{{rotation:6,duration:1.2,yoyo:true,repeat:3,ease:"sine.inOut"}},{st});']
        tw += [f'tl.fromTo("#{i}-zz{k}",{{opacity:0,y:20}},{{opacity:1,y:-30,duration:1.2,repeat:2,ease:"sine.out"}},{st+0.3+k*0.4});' for k in range(3)]
        return h, tw
    if n == 46:
        h = (f'<img id="{i}-bg" src="assets/panels/P27.png" alt="all four" style="position:absolute;left:0;top:0;width:1920px;height:1080px;">'
             '<div style="position:absolute;inset:0;background:#ff9a3c;opacity:0.22;"></div>')
        tw += [f'tl.fromTo("#{i}-bg",{{scale:1.0}},{{scale:1.07,duration:{d},ease:"sine.inOut"}},{st});']
        return h, tw
    if n == 48:
        h = '<div class="flat" style="background:#2a9d8f"></div><img class="corner" src="assets/panels/P05.png" alt="cast" style="left:1180px;top:620px;width:660px;height:371px;">'
        return h, tw
    if n == 49:
        h = '<div class="flat" style="background:#f6ecd9"></div>' + sprite(f'{i}-calc', 'calc', 1460, 600, 400)
        return h, tw
    return None

CSS = '''
    .graph { position: absolute; left: 0; top: 0; }
    .sprite { position: absolute; object-fit: contain; }
    .flat { position: absolute; inset: 0; }
    .corner { position: absolute; border-radius: 24px; border: 6px solid #3b2a1e; object-fit: cover; }
    .rcard { position: absolute; width: 520px; height: 292px; border: 6px solid #3b2a1e; border-radius: 22px; overflow: hidden; background: #fffaf0; }
    .rcard img { width: 100%; height: 100%; object-fit: cover; }
    .minig { width: 520px; height: 292px; }
'''
