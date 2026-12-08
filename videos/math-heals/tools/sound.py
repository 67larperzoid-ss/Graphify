# Sound design for "Math That Heals You Up", following the revised script's Music / SFX column
# and music map. All times are absolute seconds in the 6:30 film.
import os, re, subprocess
import numpy as np

SR = 48000

# (file, start, end, media_start, fade_in, fade_out, [(t, gain), ...] gain keyframes, absolute time)
MUSIC = [
    ('play.mp3', 20, 57, 0, 0.5, 2.0, [(20, 1.0), (22.5, 1.0), (23.5, 0.75)]),                         # main theme P4-7
    ('main-road-mark-july.mp3', 56, 153.2, 0, 1.0, 2.0,                                                  # lullaby P8-19
        [(56, 0.9), (99, 0.9), (100.5, 0.45), (111, 0.45), (112.5, 0.9), (137.5, 0.9), (138.5, 0.55), (146.5, 0.55), (147.5, 0.9), (151.5, 0.7)]),
    ('lift-me-up-mark-july.mp3', 152.6, 253.4, 0, 1.0, 1.5,                                                # plucked strings P20-31
        [(152.6, 0.9), (217.5, 0.9), (218.5, 0.6), (233.5, 0.6), (234.2, 0.06), (243.6, 0.06), (244.4, 0.9)]),
    ('bust-a-move.mp3', 253, 351.4, 0, 1.0, 2.0, [(253, 0.85)]),                                       # marimba P32-43
    ('play.mp3', 350.4, 389.6, 39.8, 1.0, 0.5,                                                           # theme returns P44-50
        [(350.4, 0.9), (367, 0.9), (368, 1.2), (371, 1.2), (372, 0.4), (376.5, 0.4), (377.5, 0.8), (387, 1.0)]),
]

def cues():
    c = []
    add = lambda t, f, v=0.55, d=None: c.append((t, f, v, d))
    # P1-3 night ward: room tone, clock, monitor (ambience ducked during P2)
    for k in range(20):
        add(k + 0.5, 'tick.wav', 0.1 if not 7 <= k < 13 else 0.05)
    for k in range(7):
        add(k + 0.1, 'beep.wav', 0.22)
    add(4, 'page-scuffle.mp3', 0.25)                                   # sheet rustle
    add(7, 'heartbeat-cinematic.mp3', 0.6, 6.0)                        # fast heartbeat rising
    add(12, 'exhale.wav', 0.35)                                        # small gasp
    add(14, 'creak.wav', 0.5)
    for k in range(4):
        add(14.3 + k * 0.32, 'foley-footstep-wood.mp3', 0.35)
    add(16, 'cartsqueak.wav', 0.35)
    add(18, 'ding-digital-reveal.mp3', 0.55)
    add(19, 'sting.wav', 0.5)
    # P4 title
    add(20.6, 'whoosh-clap-soft.mp3', 0.5); add(20.8, 'ui-glass-chime.mp3', 0.4); add(27, 'thunk.wav', 0.55)
    # P5 line-up
    add(28, 'boing.wav', 0.45)
    for t in (29, 34, 36, 38):
        add(t, 'pop.wav', 0.45)
    add(35, 'beep.wav', 0.3); add(35.18, 'beep.wav', 0.3)              # beep-boop
    # P6-7
    add(42, 'ui-glass-chime.mp3', 0.4); add(44, 'pianonote.wav', 0.45); add(46, 'heartdouble.wav', 0.55)
    for t in (50, 50.45, 50.9):
        add(t, 'knock.wav', 0.55)
    add(54, 'whoosh-clap-soft.mp3', 0.55)
    # P8-19 Part 1
    add(55.2, 'xylorun.wav', 0.45); add(58, 'mouse-click-gentle.mp3', 0.45)
    t, ibi = 62.2, 0.6                                                 # heartbeat slows ~100 -> ~70 bpm
    while t < 69.6:
        add(t, 'heartslow.wav', 0.45); t += ibi; ibi = min(0.86, ibi + 0.035)
    add(69, 'exhale.wav', 0.3)
    add(70, 'exhale.wav', 0.35); add(74, 'clink.wav', 0.4)
    for k in range(7):                                                 # Fibonacci notes + blocks
        add(79 + k, f'xylo{k}.wav', 0.45); add(79.15 + k, 'tok.wav', 0.3)
    add(91, 'tok.wav', 0.5); add(91.08, 'tok.wav', 0.45); add(92, 'plink.wav', 0.4)
    add(94.2, 'ticktock.wav', 0.35); add(98, 'ding-digital-reveal.mp3', 0.55); add(98.1, 'crowd-cheer-woo.mp3', 0.18, 1.8)
    add(101, 'piano13.wav', 0.55); add(108, 'chime.wav', 0.4); add(110, 'chime.wav', 0.4)
    add(112, 'birds.wav', 0.3); add(113, 'ui-glass-chime.mp3', 0.35); add(117, 'tok.wav', 0.45)
    for t in (122, 122.3, 122.6, 123.0, 123.4, 127, 127.3, 127.7, 128.1, 128.5):
        add(t, 'keyboard-key-clicky.mp3', 0.35)
    add(124, 'beep.wav', 0.35); add(129, 'beep.wav', 0.35)
    add(132, 'harp.wav', 0.45); add(132.5, 'shimmer.wav', 0.3)
    add(141, 'ui-error-1.mp3', 0.5); add(142, 'impact-hard-thud-swoop.mp3', 0.45); add(145, 'chime.wav', 0.35)
    add(149, 'snore.wav', 0.4); add(152, 'whoosh-clap-soft.mp3', 0.35)
    # P20-31 Part 2
    add(153, 'rooster.wav', 0.4); add(154, 'swish-fast-high.mp3', 0.35); add(154.5, 'xylorun.wav', 0.4)
    t = 160.3
    while t < 168:
        add(t, 'beep.wav', 0.25); t += 0.8                             # 75 bpm monitor
    add(160.5, 'pencil-writing-notebook.mp3', 0.22, 6.5)
    for k in range(6):
        add(160.4 + k * 0.22, 'foley-footstep-wood.mp3', 0.2)
    for t in (170, 172, 174):
        add(t, 'pop.wav', 0.45)
    add(182, 'slidewhistle.wav', 0.4); add(184, 'mouse-click-hard.mp3', 0.45)
    add(186, 'page-scuffle.mp3', 0.3); add(187.4, 'page-scuffle.mp3', 0.3); add(188.8, 'page-scuffle.mp3', 0.25)
    add(187, 'swish-fast-high.mp3', 0.3)
    for t in (197, 198, 199, 200):
        add(t, 'tok.wav', 0.35)
    add(202, 'beep.wav', 0.35)
    add(204, 'countdown-ticking-tense.mp3', 0.25, 4.0); add(210, 'beep.wav', 0.35)
    add(215, 'crowd-cheer-woo.mp3', 0.25, 2.5); add(217, 'squeak.wav', 0.4)
    add(220, 'ui-glass-chime.mp3', 0.45)
    add(229, 'ding-bell-swoop.mp3', 0.45); add(229.2, 'shimmer.wav', 0.3)
    add(234.5, 'lowtone.wav', 0.45); add(235.8, 'heartslow.wav', 0.5); add(238, 'dun.wav', 0.55)
    for k in range(6):
        add(245 + k * 0.8, 'pop.wav', 0.45)
    add(250, 'phonering.wav', 0.3); add(251, 'whoosh-clap-soft.mp3', 0.35)
    # P32-43 Part 3
    add(252, 'growl.wav', 0.5); add(253.2, 'xylorun.wav', 0.4); add(257, 'impact-plate-heavy-1.mp3', 0.3)
    add(261, 'boing.wav', 0.4); add(264, 'pop.wav', 0.45)
    add(268, 'pour.wav', 0.45); add(270, 'clink.wav', 0.4); add(271, 'pop.wav', 0.45)
    add(276, 'impact-soft-heavy-1.mp3', 0.55); add(279, 'impact-soft-heavy-1.mp3', 0.55)
    add(284.5, 'pencil-writing-notebook.mp3', 0.25, 1.6); add(288.5, 'pop.wav', 0.4); add(290, 'pop.wav', 0.4)
    add(294, 'impact-soft-heavy-1.mp3', 0.5); add(295, 'pencil-writing-notebook.mp3', 0.25, 1.6)
    for t in (300, 303, 306):
        add(t, 'pencil-writing-notebook.mp3', 0.25, 1.4)
    add(309, 'marker.wav', 0.35); add(313, 'marker.wav', 0.35)
    for t in (311, 312, 315, 316):
        add(t, 'pop.wav', 0.35)
    add(320, 'whoosh-clap-soft.mp3', 0.35)
    for t in (324, 324.7, 325.3, 326):
        add(t, 'pop.wav', 0.4)
    for t in (329, 330.5, 332, 333.5):
        add(t, 'gametick.wav', 0.4)
    add(333.7, 'ding-bell-swoop.mp3', 0.55)                           # fanfare on "42"
    add(337, 'ding-digital-reveal.mp3', 0.4); add(337.1, 'partyhorn.wav', 0.4); add(340, 'crowd-cheer-woo.mp3', 0.15, 1.5)
    add(345, 'chew.wav', 0.45); add(347, 'clink.wav', 0.35)
    # P44-50 recap and ending
    add(351, 'whoosh-clap-soft.mp3', 0.45); add(355, 'ui-glass-chime.mp3', 0.4)
    add(359, 'pop.wav', 0.45); add(363, 'pop.wav', 0.45)
    add(368.5, 'heartdouble.wav', 0.4)
    add(373, 'snore.wav', 0.4); add(375, 'beep.wav', 0.18)
    add(377, 'page-turn-quick.mp3', 0.45); add(382, 'page-turn-quick.mp3', 0.45)
    add(387, 'boing.wav', 0.4); add(389, 'finalhit.wav', 0.6)
    # per-file trims so every sound sits at a similar loudness
    TRIM = {'beep.wav': 2.4}
    return [(t, f, v * TRIM.get(f, 1), d) for t, f, v, d in c]

AMBIENCE = [  # (file, start, end, vol keyframes)
    ('roomtone.wav', 0, 21, [(0, 1.0), (7, 1.0), (7.5, 0.5), (13, 0.5), (13.5, 1.0), (19, 1.0), (21, 0.0)]),
]

def _load(path, ms=0.0, d=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ms), '-i', path] + (['-t', str(d)] if d else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.float32).reshape(-1, 2).copy()

def _env(n, st, keys):
    tt = st + np.arange(n) / SR
    return np.interp(tt, [k[0] for k in keys], [k[1] for k in keys])[:, None]

def build(proj, total, music_vol, vo_dir=None, warp=None):
    W = warp or (lambda t: t)
    mix = np.zeros((int(total * SR) + SR, 2), np.float32)
    music = np.zeros_like(mix)
    def place(buf, x, st):
        i = int(st * SR); x = x[:len(buf) - i]; buf[i:i + len(x)] += x
    def fades(x, fi, fo):
        n = len(x)
        if fi: m = min(n, int(fi * SR)); x[:m] *= np.linspace(0, 1, m)[:, None]
        if fo: m = min(n, int(fo * SR)); x[n - m:] *= np.linspace(1, 0, m)[:, None]
        return x
    for f, st, en, ms, fi, fo, keys in MUSIC:
        st, en, keys = W(st), W(en), [(W(t), g) for t, g in keys]
        x = _load(f'{proj}/assets/music/{f}', ms, en - st)
        need = int((en - st) * SR)
        if len(x) < need:  # loop before the track's own fade-out ending
            x = x[:max(SR * 10, len(x) - 6 * SR)]
        while len(x) < need:  # track shorter than its re-timed span: loop it with a 1 s crossfade
            y = _load(f'{proj}/assets/music/{f}', ms + 8.0); y = y[:max(SR * 10, len(y) - 6 * SR)]; xf = SR
            y[:xf] *= np.linspace(0, 1, xf)[:, None]; x[-xf:] *= np.linspace(1, 0, xf)[:, None]
            x = np.concatenate([x[:-xf], x[-xf:] + y[:xf], y[xf:]])
        x = x[:need]
        x = fades(x * _env(len(x), st, keys), fi, fo)
        place(music, x, st)
    for f, st, en, keys in AMBIENCE:
        st, en, keys = W(st), W(en), [(W(t), g) for t, g in keys]
        x = _load(f'{proj}/assets/sfx/{f}')
        reps = int(np.ceil((en - st) * SR / len(x)))
        x = np.tile(x, (reps, 1))[:int((en - st) * SR)]
        place(mix, x * _env(len(x), st, keys), st)
    for t, f, v, d in cues():
        t = W(t)
        place(mix, fades(_load(f'{proj}/assets/sfx/{f}', 0, d) * v, 0, 0.3 if d else 0), t)
    # voice: music sits about 10 dB under any line
    if vo_dir and os.path.isdir(vo_dir):
        vo = np.zeros_like(mix)
        for f in sorted(os.listdir(vo_dir)):
            m = re.match(r'(\d+(?:\.\d+)?)_', f)
            if m: place(vo, _load(os.path.join(vo_dir, f)), float(m.group(1)))
        lvl = np.abs(vo).max(axis=1)
        k = int(0.25 * SR); act = np.convolve((lvl > 0.02).astype(np.float32), np.ones(k) / k, 'same')
        music *= (1 - 0.68 * np.clip(act * 3, 0, 1))[:, None]
        mix += vo * 1.6
    mix += music * music_vol
    return mix[:int(total * SR)]

CREDITS_AUDIO = ('Music (Cardboard music library): "Play" by Qube; "Main Road" and "Lift Me Up" by Mark July; '
                 '"Bust A Move" by Stan Town. Sound effects: Cardboard SFX library, plus original sounds made for this video.')
