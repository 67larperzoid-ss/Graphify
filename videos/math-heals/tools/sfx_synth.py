# Synthesized cartoon SFX (deterministic). Writes WAVs into assets/sfx.
import numpy as np, wave, sys, os
SR = 48000; OUT = sys.argv[1]; rng = np.random.default_rng(7)
def t(d): return np.arange(int(d*SR))/SR
def env(n, a=0.005, r=None):
    e = np.ones(n); A = max(1, int(a*SR)); e[:A] = np.linspace(0, 1, A)
    if r is not None: e *= np.exp(-np.arange(n)/SR/r)
    return e
def save(name, x, peak=0.8):
    x = np.asarray(x, float); x = x/ (np.abs(x).max()+1e-9) * peak
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def sweep(f0, f1, d, shape='lin'):
    tt = t(d); f = np.linspace(f0, f1, len(tt)) if shape=='lin' else f0*(f1/f0)**(tt/d)
    return np.sin(2*np.pi*np.cumsum(f)/SR)
def lp(x, k):  # simple one-pole lowpass, k in (0,1)
    y = np.zeros_like(x); a = 0.0
    for i, v in enumerate(x): a += k*(v-a); y[i] = a
    return y
def note(f, d, r=0.35, harm=(1, .35, .15)):
    tt = t(d); return sum(h*np.sin(2*np.pi*f*(i+1)*tt) for i, h in enumerate(harm)) * env(len(tt), .003, r)
def mallet(f, d=0.6): return note(f, d, 0.18, (1, 0, .25, 0, .1))
def cat(*xs, gap=0.0):
    g = np.zeros(int(gap*SR)); out = []
    for x in xs: out += [x, g]
    return np.concatenate(out)
def place(total, items):
    y = np.zeros(int(total*SR))
    for at, x in items:
        i = int(at*SR); x = x[:len(y)-i]; y[i:i+len(x)] += x
    return y
C = [261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 493.88]
# boing: falling wobbling tone
tt = t(0.7); f = 180 + 220*np.exp(-tt*4)*(1+0.5*np.sin(2*np.pi*14*tt))
save('boing.wav', np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(tt), .002, .35))
# slide whistle up then down
save('slidewhistle.wav', cat(sweep(600, 1400, .45, 'exp'), sweep(1400, 900, .25, 'exp')) * np.hanning(int(.7*SR))**.3)
# xylophone run (8 notes up)
scale = [523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1174.66, 1318.5]
save('xylorun.wav', place(1.2, [(i*.07, mallet(f)) for i, f in enumerate(scale)]))
# single xylophone notes rising (for Fibonacci count): one file per pitch
for i, f in enumerate(scale): save(f'xylo{i}.wav', mallet(f), .6)
# piano 13 notes C..C chromatic, 0.45 s apart
pn = [261.63*2**(k/12) for k in range(13)]
save('piano13.wav', place(13*.46+1, [(i*.46, note(f, 1.2, .5, (1, .5, .25, .12))) for i, f in enumerate(pn)]), .7)
save('pianonote.wav', note(392, 1.4, .6, (1, .5, .25, .12)), .6)
# chime (soft bell)
save('chime.wav', note(1318.5, 1.6, .7, (1, 0, .4, 0, 0, .2)), .5)
# harp glide
save('harp.wav', place(2.6, [(i*.06, note(f, 1.2, .5, (1, .3))) for i, f in enumerate([C[j % 7]*2**(j//7) for j in range(28)])]), .6)
# wooden tok / plink / knock
tok = (mallet(900, .15) + 0.4*rng.standard_normal(int(.15*SR))*env(int(.15*SR), .001, .01))
save('tok.wav', tok, .6); save('plink.wav', note(2093, .5, .12, (1, .2)), .5)
k1 = lp(rng.standard_normal(int(.12*SR)), .15)*env(int(.12*SR), .001, .025) + .6*note(140, .12, .03, (1,))
save('knock.wav', k1, .7); save('knock3.wav', place(1.0, [(0, k1), (.28, k1), (.56, k1)]), .7)
# tick-tock
tk = rng.standard_normal(int(.03*SR))*env(int(.03*SR), .0005, .004)
save('ticktock.wav', place(3.0, [(i*.5, tk*(1 if i % 2 else .7)) for i in range(6)]), .5)
# game-show tick (short square blip)
gt = np.sign(np.sin(2*np.pi*1200*t(.06)))*env(int(.06*SR), .001, .02); save('gametick.wav', gt, .4)
# phone ring (two bursts of 440+480 trill)
rt = t(.8); ring = (np.sin(2*np.pi*440*rt)+np.sin(2*np.pi*480*rt))*(np.sin(2*np.pi*20*rt) > 0)
save('phonering.wav', cat(ring, np.zeros(int(.2*SR)), ring)[:int(1.6*SR)]*.8, .5)
# party horn (buzzy rising blat)
pt = t(.6); pf = 300+500*np.minimum(1, pt/.15)
save('partyhorn.wav', np.sign(np.sin(2*np.pi*np.cumsum(pf)/SR))*env(len(pt), .01, .4)*np.hanning(len(pt))**.2, .4)
# low warning "dun" and low tone
save('dun.wav', note(73.4, 1.8, .9, (1, .5, .2)), .8)
save('lowtone.wav', note(110, 2.0, 1.2, (1, .2)), .6)
# squeak (short high chirp), marker squeak
save('squeak.wav', sweep(1800, 2600, .18)*env(int(.18*SR), .005, .08), .4)
save('marker.wav', place(1.2, [(i*.14, sweep(2200, 2600, .1)*np.hanning(int(.1*SR))) for i in range(8)]), .25)
# breath/sigh/exhale (filtered noise swell)
n = int(1.2*SR); br = lp(rng.standard_normal(n), .08)*np.sin(np.linspace(0, np.pi, n))**1.5
save('exhale.wav', br, .35)
# room tone (brown-ish noise, 10 s loopable) and hospital hum
n = 10*SR; rt = lp(rng.standard_normal(n), .01) + 0.25*np.sin(2*np.pi*60*t(10))
save('roomtone.wav', rt*np.r_[np.linspace(0,1,SR//2), np.ones(n-SR), np.linspace(1,0,SR//2)], .15)
# birds: random chirps over 8 s
ch = lambda: sweep(3200, 4200, .06)*np.hanning(int(.06*SR))
items = []; tt0 = 0.2
while tt0 < 7.5:
    for j in range(rng.integers(2, 5)): items.append((tt0+j*.09, ch()*rng.uniform(.4, 1)))
    tt0 += rng.uniform(.5, 1.3)
save('birds.wav', place(8, items), .35)
# rooster (cartoon): bright buzzy glides "cock-a-doodle-doo"
def crow(f0, f1, d):
    x = sweep(f0, f1, d, 'exp'); return np.tanh(3*x)*np.hanning(len(x))
save('rooster.wav', cat(crow(500, 700, .18), crow(700, 650, .12), crow(650, 800, .16), crow(900, 600, .7), gap=.04), .5)
# stomach growl: low wobble noise
n = int(1.4*SR); g = lp(rng.standard_normal(n), .03)*(1+np.sin(2*np.pi*7*t(1.4)))*np.hanning(n)
save('growl.wav', g + .5*np.sin(2*np.pi*np.cumsum(90+30*np.sin(2*np.pi*3*t(1.4)))/SR)*np.hanning(n), .6)
# milk pour: gurgle (noise with amplitude bubbles)
n = int(1.6*SR); pour = lp(rng.standard_normal(n), .2)*(0.6+0.4*np.sin(2*np.pi*11*t(1.6)))*np.hanning(n)
save('pour.wav', pour, .35)
# chewing: muffled bursts
cw = lambda: lp(rng.standard_normal(int(.12*SR)), .05)*np.hanning(int(.12*SR))
save('chew.wav', place(2.0, [(i*.32, cw()) for i in range(6)]), .4)
# spoon clink / glass clink (high metallic)
save('clink.wav', note(3136, .6, .15, (1, 0, 0, .3)), .45)
# cart wheel squeak (two squeaks)
sq = sweep(1500, 1300, .15)*np.hanning(int(.15*SR)); save('cartsqueak.wav', place(.8, [(0, sq), (.35, sq)]), .3)
# single slow heartbeat (lub-dub)
hb = lambda f: note(f, .2, .05, (1, .3))
save('heartslow.wav', place(1.0, [(0, hb(55)), (.22, .7*hb(50))]), .8)
save('heartdouble.wav', place(1.4, [(0, hb(55)), (.22, .7*hb(50)), (.7, hb(55)), (.92, .7*hb(50))]), .8)
# thunk (title lands)
save('thunk.wav', note(90, .35, .08, (1, .4)) + .3*lp(rng.standard_normal(int(.35*SR)), .1)*env(int(.35*SR), .001, .03), .7)
print('ok')
# door creak: slow scraping glide with buzzy grain
n = int(1.1*SR); f = 140 + 90*np.sin(np.linspace(0, 2.2, n))
cr = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (0.5+0.5*np.sin(2*np.pi*31*t(1.1)))
save('creak.wav', lp(cr, .25)*np.hanning(n), .35)
# pizzicato sting (two plucks)
save('sting.wav', place(.8, [(0, note(392, .4, .1, (1, .4))), (.16, note(523.25, .5, .12, (1, .4)))]), .5)
# final hit (bright major chord stab)
save('finalhit.wav', sum(note(f, 2.0, .7, (1, .4, .2)) for f in (261.63, 329.63, 392.0, 523.25)) + note(65.4, 2.0, .4, (1, .5)), .8)
print('extra ok')
