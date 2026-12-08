"""Generate the HyperFrames project for 'Math That Heals You Up' from timeline.py."""
import sys, os, json, html, re, importlib.util
K, PROJ = sys.argv[1], sys.argv[2]
sys.path.insert(0, K)
import custom_panels as CP
spec = importlib.util.spec_from_file_location('tl', f'{K}/timeline.py'); tl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tl)
P = tl.P; ts = tl.ts
VO_ON = os.path.exists(f'{PROJ}/assets/vo')   # voice clips present later

SCENES = [('intro', 1, 7), ('part1', 8, 19), ('part2', 20, 31), ('part3', 32, 43), ('outro', 44, 50)]
panels = {p[0]: dict(n=p[0], s=ts(p[1]), e=ts(p[2]), cam=p[3], vo=p[4], txt=p[5], sfx=p[6]) for p in P}
TOTAL = 390
esc = lambda s: html.escape(s).replace('\n', '<br>')

SPEAKER_COL = {'Narrator': '#fdf6e3', 'Nurse Kai': '#9ff0e2', 'Beat': '#ffb3a7', 'Calc': '#ffe08a', 'Lolo': '#bfe3ff'}
ICON_X = [0.19, 0.32, 0.445, 0.57, 0.70, 0.83]

def caption_cues(p):
    d = p['e'] - p['s']; lines = p['vo']
    if not lines: return []
    words = [len(l[1].split()) for l in lines]; tot = sum(words)
    a, b = 0.5, d - 0.4; gap = 0.25
    avail = (b - a) - gap * (len(lines) - 1)
    out, t = [], a
    for (spk, line, *sub), w in zip(lines, words):
        dur = avail * w / tot
        text = sub[0] if sub else line
        if sub: text = f'<i>{esc(line)}</i><br>{esc(sub[0])}'
        else: text = esc(text)
        out.append((t, dur, spk, text)); t += dur + gap
    return out

def text_el(sid, n, k, start, dur, text, style):
    i = f'{sid}-t{n}-{k}'
    css, inner_cls = '', 'tx'
    if style == 'title':
        css = 'left:0;right:0;top:150px;text-align:center;'; inner_cls = 'tx title'
    elif style == 'chapter':
        css = 'left:0;right:0;top:70px;text-align:center;'; inner_cls = 'tx chapter'
    elif style.startswith('tag:'):
        x, y = map(float, style[4:].split(','))
        css = f'left:{int(x*1920)-300}px;width:600px;top:{int(y*1080)}px;text-align:center;'; inner_cls = 'tx tag'
    elif style.startswith('door:'):
        x = float(style[5:]); css = f'left:{int(x*1920)-150}px;width:300px;top:90px;text-align:center;'; inner_cls = 'tx door'
    elif style.startswith('icon:'):
        x = ICON_X[int(style[5:])]; css = f'left:{int(x*1920)-100}px;width:200px;top:170px;text-align:center;'; inner_cls = 'tx door'
    elif style.startswith('rline:'):
        r = int(style[6:]); css = f'left:1330px;top:{230+r*120}px;'; inner_cls = 'tx eq'
    elif style.startswith('line:'):
        r = int(style[5:]); css = f'left:150px;top:{150+r*115}px;'; inner_cls = 'tx chalk'
    elif style in ('eq', 'fact'):
        css = 'left:0;right:0;top:70px;text-align:center;'; inner_cls = 'tx eq'
    elif style == 'eq2':
        css = 'left:0;right:0;top:190px;text-align:center;'; inner_cls = 'tx eq'
    elif style == 'stamp':
        css = 'left:0;right:0;top:300px;text-align:center;'; inner_cls = 'tx stamp'
    elif style == 'warn':
        css = 'left:0;right:0;top:70px;text-align:center;'; inner_cls = 'tx warn'
    elif style in ('credits', 'refs'):
        css = 'left:120px;top:110px;width:1150px;'; inner_cls = 'tx card'
        if style == 'credits':
            inner_cls = 'tx card light'
            text = ('<b>MATH THAT HEALS YOU UP</b><br><br>Voices<br>Narrator: Matt<br>Nurse Kai: Luis<br>Beat: Seb<br>Calc: Uno<br>Lolo Tino: Vosh'
                    '<br><br>Script: Ryan Castro<br>Illustrations: Canva AI<br>Music: Cardboard library')
        else:
            text = ('<b>REFERENCES</b><br><small>Aroor, Singh &amp; Goldstein (2017). BE-FAST. <i>Stroke</i>, 48(2).<br>'
                    'Bradt, Dileo &amp; Shim (2013). Music interventions for preoperative anxiety. Cochrane.<br>'
                    'Brownlee (2015). The golden ratio: Design\'s biggest myth. Fast Company.<br>'
                    'Burns &amp; Buttner (n.d.). ECG rate interpretation. LITFL.<br>'
                    'Cleveland Clinic (n.d.). BE FAST: How to spot a stroke.<br>'
                    'Gotham et al. (n.d.). Open Music Theory (2nd ed.).<br>'
                    'Klabunde (n.d.). Electrocardiogram. Cardiovascular Physiology Concepts.</small>')
        return (f'<div id="{i}" class="clip ov" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="2" style="{css}">'
                f'<div id="{i}-in" class="{inner_cls}">{text}</div></div>'), i, style
    return (f'<div id="{i}" class="clip ov" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="2" style="{css}">'
            f'<span id="{i}-in" class="{inner_cls}">{esc(text)}</span></div>'), i, style

def scene(sid, a, b):
    s0 = panels[a]['s']; s1 = panels[b]['e']; dur = s1 - s0
    els, tw = [], []
    for n in range(a, b + 1):
        p = panels[n]; st = p['s'] - s0; d = p['e'] - p['s']
        pid = f'{sid}-p{n}'
        cust = CP.panel(n, pid, st, d)
        if cust:
            els.append(f'<div id="{pid}" class="clip pnl paper" data-start="{st:.2f}" data-duration="{d:.2f}" data-track-index="0">{cust[0]}</div>')
            tw.extend(cust[1]); cam = 'none'
        else:
            img = 5 if n == 50 else n
            els.append(f'<div id="{pid}" class="clip pnl" data-start="{st:.2f}" data-duration="{d:.2f}" data-track-index="0">'
                       f'<img id="{pid}-img" src="assets/panels/P{img:02d}.png" alt="Panel {n}"></div>')
            cam = p['cam']
        if cam == 'in': tw.append(f'tl.fromTo("#{pid}-img",{{scale:1}},{{scale:1.08,duration:{d},ease:"sine.inOut"}},{st});')
        elif cam == 'out': tw.append(f'tl.fromTo("#{pid}-img",{{scale:1.08}},{{scale:1,duration:{d},ease:"sine.inOut"}},{st});')
        elif cam == 'panR': tw.append(f'tl.fromTo("#{pid}-img",{{scale:1.08,x:50}},{{scale:1.08,x:-50,duration:{d},ease:"sine.inOut"}},{st});')
        elif cam == 'shake':
            tw.append(f'tl.fromTo("#{pid}-img",{{scale:1.02}},{{scale:1.07,duration:{d},ease:"sine.inOut"}},{st});')
            tw.append(f'tl.fromTo("#{pid}-img",{{x:0}},{{x:12,duration:0.07,yoyo:true,repeat:3,ease:"none"}},{st+1.0});')
        # overlays
        for k, (off, text, style) in enumerate(p['txt']):
            tstart = st + off
            tdur = 2.2 if style == 'chapter' else max(2.0, d - off - 0.1)
            if style == 'title': tdur = d - off - 0.3
            h, i, sty = text_el(sid, n, k, tstart, tdur, text, style)
            els.append(h)
            if sty == 'stamp':
                tw.append(f'tl.fromTo("#{i}-in",{{scale:2.2,opacity:0,rotation:-12}},{{scale:1,opacity:1,rotation:-8,duration:0.25,ease:"power3.in"}},{tstart});')
            elif sty in ('credits', 'refs'):
                tw.append(f'tl.fromTo("#{i}-in",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"power2.out"}},{tstart});')
                tw.append(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.03,duration:{tdur-0.6:.2f},ease:"sine.inOut"}},{tstart+0.5});')
            else:
                tw.append(f'tl.fromTo("#{i}-in",{{scale:0.8,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"}},{tstart});')
        # captions
        for k, (t, cd, spk, text) in enumerate(caption_cues(p)):
            ci = f'{sid}-c{n}-{k}'
            col = SPEAKER_COL.get(spk, '#fff')
            els.append(f'<div id="{ci}" class="clip cap" data-start="{st+t:.2f}" data-duration="{cd:.2f}" data-track-index="3">'
                       f'<span id="{ci}-in" class="capbox"><b style="color:{col}">{esc(spk.upper())}</b> {text}</span></div>')
            tw.append(f'tl.fromTo("#{ci}-in",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.18,ease:"power2.out"}},{st+t:.2f});')
    if sid != 'intro':
        els.append(f'<div id="{sid}-wipe" class="clip wipe" data-start="0" data-duration="0.6" data-track-index="4" data-layout-ignore></div>')
        tw.append(f'tl.fromTo("#{sid}-wipe",{{x:0}},{{x:2000,duration:0.55,ease:"power2.in"}},0);')
    body = '\n    '.join(els)
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #fdf6e3; overflow: hidden; font-family: Nunito, sans-serif; }}
    .pnl {{ position: absolute; inset: 0; overflow: hidden; }}
    .pnl img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
    .ov {{ position: absolute; }}
    .tx {{ display: inline-block; color: #3b2a1e; font-weight: 900; }}
    .title {{ font-size: 120px; line-height: 1.05; color: #fffaf0; letter-spacing: 2px; text-shadow: 0 6px 0 #3b2a1e, 0 0 2px #3b2a1e; -webkit-text-stroke: 3px #3b2a1e; }}
    .chapter {{ background: #2a9d8f; color: #fffaf0; font-size: 56px; padding: 14px 44px; border-radius: 60px; border: 5px solid #3b2a1e; }}
    .tag {{ background: #fffaf0; font-size: 44px; padding: 8px 28px; border-radius: 40px; border: 4px solid #3b2a1e; }}
    .door {{ font-size: 110px; color: #fffaf0; -webkit-text-stroke: 3px #3b2a1e; }}
    .chalk {{ font-family: Inter, sans-serif; font-size: 72px; color: #fffaf0; font-weight: 700; }}
    .eq {{ font-family: Inter, sans-serif; background: #fffaf0; font-size: 60px; font-weight: 700; padding: 12px 40px; border-radius: 26px; border: 5px solid #3b2a1e; }}
    .stamp {{ font-size: 190px; color: #e63946; -webkit-text-stroke: 4px #3b2a1e; }}
    .warn {{ font-family: Inter, sans-serif; background: #e63946; color: #fffaf0; font-size: 58px; padding: 12px 40px; border-radius: 26px; border: 5px solid #3b2a1e; }}
    .card {{ font-size: 46px; line-height: 1.35; color: #3b2a1e; font-weight: 700; }}
    .card small {{ font-size: 30px; font-weight: 400; line-height: 1.5; }}
    .cap {{ position: absolute; left: 0; right: 0; bottom: 56px; text-align: center; }}
    .capbox {{ display: inline-block; max-width: 1500px; background: rgba(30,22,16,0.78); color: #fffaf0; font-size: 40px; font-weight: 700; padding: 10px 28px; border-radius: 18px; line-height: 1.3; }}
    .capbox b {{ font-size: 28px; letter-spacing: 1px; margin-right: 8px; }}
    .wipe {{ position: absolute; inset: 0; background: #2a9d8f; }}
    .paper {{ background: #f6ecd9; }}
    .light {{ color: #fffaf0 !important; }}
    {CP.CSS}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    {body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tw).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
''', s0, dur

os.makedirs(f'{PROJ}/compositions', exist_ok=True)
hosts = []
for sid, a, b in SCENES:
    src, s0, dur = scene(sid, a, b)
    open(f'{PROJ}/compositions/{sid}.html', 'w').write(src)
    hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s0}" data-duration="{dur}" '
                 f'data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')

# ---- audio ----
SFX = {'pop': 'pop.wav', 'ding': 'ding-digital-reveal.mp3', 'whoosh': 'whoosh-clap-soft.mp3', 'beep': 'beep.wav', 'xylo': 'xylo.wav',
       'clack': 'impact-soft-heavy-1.mp3', 'clunk': 'impact-soft-heavy-1.mp3', 'drum': 'impact-soft-heavy-1.mp3', 'boing': 'impact-soft-heavy-1.mp3',
       'buzz': 'ui-error-1.mp3', 'warn': 'ui-error-1.mp3', 'sparkle': 'ui-glass-chime.mp3', 'shing': 'ui-glass-chime.mp3', 'shimmer': 'shimmer.wav',
       'snore': 'snore.wav', 'tap': 'tick.wav', 'tick': 'tick.wav', 'chalk': 'tick.wav', 'marker': 'tick.wav', 'fanfare': 'ding-bell-swoop.mp3',
       'tada': 'ding-bell-swoop.mp3', 'confetti': 'ding-bell-swoop.mp3', 'cheer': 'ding-bell-swoop.mp3', 'hit': 'ding-bell-swoop.mp3',
       'heartfast': 'heartbeat-cinematic.mp3', 'slide': 'whoosh-clap-soft.mp3', 'clink': 'ui-glass-chime.mp3'}
GAIN = {'heartfast': 0.5, 'snore': 0.5, 'tick': 0.35, 'tap': 0.35, 'chalk': 0.3, 'marker': 0.3, 'beep': 0.3, 'pop': 0.45}
import subprocess
DUR = {}
def fdur(f):
    if f not in DUR:
        DUR[f] = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{PROJ}/assets/sfx/{f}'],capture_output=True,text=True).stdout.strip())
    return DUR[f]
aud, k = [], 0
for p in panels.values():
    for cue in p['sfx']:
        name, _, at = cue.partition('@')
        times = [float(at)] if at else ([0.5, 2.0, 3.5, 5.0] if name == 'monitor' else [0.3])
        if name == 'monitor': name = 'beep'
        if name not in SFX: continue
        for t in times:
            k += 1
            aud.append(f'<audio id="sfx{k}" src="assets/sfx/{SFX[name]}" data-start="{p["s"]+t:.2f}" data-duration="{fdur(SFX[name]):.2f}" data-track-index="11" data-volume="{GAIN.get(name, 0.55)}"></audio>')
MV = 0.22 if VO_ON else 0.42
MUSIC = [('m-theme', 'play.mp3', 20, 35, 0), ('m-lullaby', 'main-road-mark-july.mp3', 55, 98, 0), ('m-strings', 'lift-me-up-mark-july.mp3', 153, 99, 0),
         ('m-marimba', 'bust-a-move.mp3', 252, 96, 0), ('m-finale', 'play.mp3', 351, 39, 26)]
for mid, f, st, d, ms in MUSIC:
    aud.append(f'<audio id="{mid}" src="assets/music/{f}" data-start="{st}" data-duration="{d}" data-media-start="{ms}" data-track-index="10" '
               f'data-volume="{MV}" data-fade-in="1.5" data-fade-out="2"></audio>')
if VO_ON:
    for f in sorted(os.listdir(f'{PROJ}/assets/vo')):
        m = re.match(r'(\d+\.\d+)_', f)
        if m:
            aud.append(f'<audio id="vo-{f.split(".")[0].replace("_","-")}" src="assets/vo/{f}" data-start="{m.group(1)}" data-track-index="12" data-volume="1"></audio>')

# ---- pre-mix every cue into one track (many <audio> elements stall the renderer) ----
import numpy as np
SR = 48000
def load(path, ms=0.0, d=None):
    cmd = ['ffmpeg','-v','error','-ss',str(ms),'-i',path] + (['-t',str(d)] if d else []) + ['-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout, dtype=np.float32).reshape(-1,2).copy()
mix = np.zeros((int(TOTAL*SR)+SR, 2), np.float32)
def place(x, st, vol, fi=0, fo=0):
    n = len(x); x = x*vol
    if fi: m=min(n,int(fi*SR)); x[:m] *= np.linspace(0,1,m)[:,None]
    if fo: m=min(n,int(fo*SR)); x[n-m:] *= np.linspace(1,0,m)[:,None]
    i = int(st*SR); x = x[:len(mix)-i]; mix[i:i+len(x)] += x
for a in aud:
    src = re.search(r'src="([^"]+)"', a).group(1); g = lambda k, d=None: (re.search(k+r'="([^"]+)"', a) or [None, d])[1]
    place(load(f'{PROJ}/{src}', float(g('data-media-start', 0)), float(g('data-duration')) if g('data-duration') else None),
          float(g('data-start')), float(g('data-volume', 1)), float(g('data-fade-in', 0)), float(g('data-fade-out', 0)))
mix = mix[:int(TOTAL*SR)]
raw = f'{PROJ}/assets/mix_raw.f32'; mix.tofile(raw)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i',raw,'-af','loudnorm=I=-16:TP=-1.5:LRA=11',
                '-ar',str(SR),'-c:a','pcm_s16le',f'{PROJ}/assets/mix.wav'],check=True)
os.remove(raw)
aud = [f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio>']

index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #fdf6e3; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      {chr(10).join('      ' + h for h in hosts).strip()}
      {chr(10).join('      ' + a for a in aud).strip()}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open(f'{PROJ}/index.html', 'w').write(index)
# Standalone per-scene pages: the full-length root stalls frame capture in this environment,
# so each scene renders on its own (silent) and assemble.sh joins them and lays mix.wav under.
for sid, a, b in SCENES:
    d = panels[b]['e'] - panels[a]['s']
    h = [x for x in hosts if f'id="{sid}"' in x][0]
    h = re.sub(r'data-start="[\d.]+"', 'data-start="0"', h, count=1)
    t = re.sub(r'<div id="root"(.*?)data-duration="[\d.]+"', lambda m: f'<div id="root"{m.group(1)}data-duration="{d}"', index, 1)
    t = re.sub(r'(<div id="root"[^>]*>).*?(\s*</div>\s*<script>)', lambda m: m.group(1) + '\n      ' + h + m.group(2), t, count=1, flags=re.S)
    open(f'{PROJ}/_scene_{sid}.html', 'w').write(t)
print('scenes', len(SCENES), 'sfx', k, 'vo', VO_ON)
