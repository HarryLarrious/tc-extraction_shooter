#!/usr/bin/env python3
"""Every sound in the game, synthesized. No samples.

    python3 tools/gen_audio.py            all of it
    python3 tools/gen_audio.py rook       only the clips whose name has "rook" in it

A shot is built the way a real one reaches the ear: the muzzle blast (a
pressure spike with a negative tail), the crack of a supersonic bullet, the
action cycling, then the place answering, as convolution with a synthetic
impulse response. Each gun is then rendered as it is heard from different places,
and the plot picks one for every listener (src/audio/audio.tc):

    near      in your hands, outdoors: dry, bright, the action clearly heard
    room      in your hands, under a roof: short dense reflections, louder tail
    mid       25 to 90 blocks: crack and blast come apart, highs rolled off
    far       beyond that: a low thump, then the hills
    muffled   something solid in between: only what goes round and through

Machines, footsteps, blasts and the interface get clear, far and muffled
versions the same way. Needs numpy, scipy, ffmpeg with libvorbis."""
import concurrent.futures
import json
import pathlib
import subprocess
import sys

import numpy as np
from scipy import signal

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "pack/assets/ll/sounds"
SR = 44100


# ---------------------------------------------------------------- building blocks
def rng(name):
    return np.random.default_rng(abs(hash_(name)) % 2**32)


def hash_(s):
    h = 2166136261
    for c in s.encode():
        h = (h ^ c) * 16777619 % 2**32
    return h


def t(sec):
    return np.arange(int(sec * SR)) / SR


def filt(x, kind, hz, order=2):
    w = np.clip(np.atleast_1d(np.array(hz, float)) / (SR / 2), 1e-4, 0.98)
    sos = signal.butter(order, w if len(w) > 1 else w[0], btype=kind, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, hz, o=2):
    return filt(x, "low", hz, o)


def hp(x, hz, o=2):
    return filt(x, "high", hz, o)


def bp(x, a, b, o=2):
    return filt(x, "band", (a, b), o)


def noise(r, sec):
    return r.standard_normal(int(sec * SR))


def env(sec, attack, decay, power=1.0):
    x = t(sec)
    return np.minimum(1, x / max(attack, 1e-5)) * np.exp(-(np.maximum(0, x - attack) / decay) ** power)


def add(a, b, at=0.0, gain=1.0):
    i = int(at * SR)
    if i + len(b) > len(a):
        a = np.pad(a, (0, i + len(b) - len(a)))
    a[i:i + len(b)] += b * gain
    return a


def drive(x, k):
    return np.tanh(x * k) / np.tanh(k)


def norm(x, peak=0.95):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def fade(x, out=0.02, into=0.0005):
    n, m = min(len(x), int(out * SR)), int(into * SR)
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n) ** 2
    if m:
        x[:m] *= np.linspace(0, 1, m)
    return x


def sweep(f0, f1, sec, tau, phase=0.0):
    x = t(sec)
    f = f1 + (f0 - f1) * np.exp(-x / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / SR + phase)


def ring(freqs, sec, decays, gains, r=None):
    """Struck metal: inharmonic partials that die at their own rates."""
    x, out = t(sec), 0
    for f, d, g in zip(freqs, decays, gains):
        out = out + g * np.sin(2 * np.pi * f * x + (r.uniform(0, 6) if r is not None else 0)) * np.exp(-x / d)
    return out


# ---------------------------------------------------------------- places
def impulse(kind):
    """What a place does to a click."""
    r = rng("ir" + kind)
    if kind == "field":              # open ground: one slap, then hills far off
        x = np.zeros(int(2.4 * SR))
        x[0] = 1
        for at, g, cut in ((.031, .20, 5200), (.12, .10, 2600), (.29, .085, 1700), (.47, .07, 1200), (.74, .05, 900), (1.05, .03, 650)):
            n = int(.05 * SR + at * .1 * SR)
            x = add(x, lp(r.standard_normal(n) * np.exp(-np.arange(n) / (n * .3)), cut), at, g * .35)[:len(x)]
        tail = lp(noise(r, 2.4), 1500) * np.exp(-t(2.4) / .55) * np.minimum(1, t(2.4) / .08)
        return x + tail * .016
    if kind == "room":               # concrete: dense and quick
        x = np.zeros(int(.9 * SR))
        x[0] = 1
        for _ in range(38):
            at = r.uniform(.003, .075)
            x[int(at * SR)] += r.uniform(-1, 1) * .55 * np.exp(-at / .04)
        return x + lp(noise(r, .9), 5200) * np.exp(-t(.9) / .16) * .055
    if kind == "valley":             # a long way off: almost only answer
        x = np.zeros(int(3.2 * SR))
        x[0] = .55
        for at, g in ((.09, .3), (.21, .36), (.38, .3), (.62, .26), (.95, .2), (1.4, .13), (1.9, .08)):
            n = int((.08 + at * .16) * SR)
            x = add(x, lp(r.standard_normal(n) * np.hanning(n), 1500 / (1 + at)), at, g * .16)[:len(x)]
        return x + lp(noise(r, 3.2), 700) * np.exp(-t(3.2) / .8) * np.minimum(1, t(3.2) / .15) * .02
    if kind == "hall":               # the hub: a flooded cistern
        x = np.zeros(int(2.6 * SR))
        x[0] = 1
        for _ in range(60):
            at = r.uniform(.012, .28)
            x[int(at * SR)] += r.uniform(-1, 1) * .3 * np.exp(-at / .14)
        return x + lp(noise(r, 2.6), 3400) * np.exp(-t(2.6) / .62) * .03
    raise KeyError(kind)


IR = {}


def place(x, kind, wet=1.0, keep=None):
    if kind not in IR:
        IR[kind] = impulse(kind)
    ir = IR[kind].copy()
    ir[1:] *= wet
    y = signal.fftconvolve(np.asarray(x, float), ir)
    return y if keep is None else y[:int(keep * SR)]


def muffled(x, cut=420, body=1.0):
    """Through a wall: steep loss of highs, the lows smeared, a little structure hum."""
    y = lp(x, cut, 4) + .18 * bp(x, 160, 320) * body
    n = int(.012 * SR)
    return signal.fftconvolve(y, np.hanning(n) / np.hanning(n).sum())[:len(x)]


def distant(x, cut=1500, keep=2.4):
    return place(hp(lp(x, cut, 2), 45), "valley", 1.0, keep)


# ---------------------------------------------------------------- guns
# blast Hz (how deep), blast length, crack (how supersonic), noise cut, level of the action, tail
GUNS = {
    "rook": dict(deep=135, long=.030, crack=.55, cut=7800, act=.42, tail=.8, clack=(2300, 3700, 5200)),
    "wasp": dict(deep=165, long=.022, crack=.35, cut=8600, act=.60, tail=.55, clack=(2700, 4300, 6100)),
    "latch": dict(deep=112, long=.038, crack=.9, cut=8200, act=.46, tail=1.0, clack=(1700, 2900, 4700)),
    "marrow": dict(deep=122, long=.034, crack=.85, cut=8800, act=.50, tail=.9, clack=(2100, 3300, 5600)),
    "breaker": dict(deep=68, long=.075, crack=.25, cut=5600, act=.30, tail=1.35, clack=(900, 1700, 2900)),
    "longreach": dict(deep=78, long=.062, crack=1.35, cut=7400, act=.24, tail=1.7, clack=(1300, 2300, 3900)),
    "gristle": dict(deep=98, long=.046, crack=.95, cut=7600, act=.66, tail=1.1, clack=(1100, 1900, 3400)),
}


def blast(name, g, take):
    r = rng(f"{name}{take}")
    sec = .55
    x = t(sec)
    # the pressure wave: up in microseconds, through zero, a slow negative swing
    T = g["long"] * r.uniform(.93, 1.07)
    wave = (1 - x / (T * .42)) * np.exp(-x / (T * .42)) * 1.25
    body = sweep(g["deep"] * 2.6, g["deep"] * .55, sec, T * .8) * np.exp(-x / (T * 1.7)) * .95
    gas = lp(noise(r, sec), g["cut"]) * np.exp(-(x / (T * .55)) ** .72) * .95
    hiss = hp(noise(r, sec), 3200) * np.exp(-x / (T * .33)) * .42
    y = drive(wave + body + gas + hiss, 2.3)
    # the bullet's own crack: two sharp edges a fifth of a millisecond apart
    c = np.zeros(int(.02 * SR))
    c[2:5] = 1
    c[12:16] = -1
    return add(y, hp(c, 1300) * np.exp(-np.arange(len(c)) / 160), .0004, g["crack"] * .9), r


def action(g, r, sec=.24):
    """Bolt back, case out, bolt home."""
    out = np.zeros(int(sec * SR))
    for at, gain, k in ((.018, .55, 1.0), (.052, 1.0, .86), (.061, .5, 1.3)):
        f = [q * k * r.uniform(.97, 1.03) for q in g["clack"]]
        tick = bp(noise(r, .012), 1500, 9000) * np.exp(-t(.012) / .0022)
        hit = add(ring(f, .07, (.012, .008, .005), (.5, .34, .22), r), tick, 0, .8)
        out = add(out, hit, at, gain)
    return out


def gun(name, take):
    g = GUNS[name]
    b, r = blast(name, g, take)
    a = action(g, r)
    dry = add(b.copy(), a, 0, g["act"] * .55)
    v = {}
    v["near"] = place(dry, "field", g["tail"], 1.25)
    v["room"] = drive(place(dry, "room", 1.15 * g["tail"] ** .5, .85), 1.35)
    # further off: the crack arrives first, the blast behind it, no action at all
    c = hp(b[:int(.03 * SR)], 900) * np.exp(-t(.03)[:int(.03 * SR)] / .006)
    m = add(np.zeros(int(.5 * SR)), c, 0, .75 * g["crack"])
    m = add(m, lp(b, 2900), .055, 1.0)
    v["mid"] = place(m, "field", 1.8 * g["tail"], 1.7)
    v["far"] = distant(lp(b, 900) + .15 * lp(m[:len(b)], 1900), 950, 2.7)
    v["muffled"] = muffled(place(b, "room", 1.4, .8), 380)
    return v


def reload_parts():
    """Handling sounds, close to the ear."""
    out = {}
    r = rng("handling")
    def click(f, d=.012, n=.5, sec=.12):
        tick = bp(noise(r, .02), 1800, 9500) * np.exp(-t(.02) / .0028)
        return add(ring(f, sec, [d, d * .7, d * .45], (.6, .4, .25), r), tick, 0, n)
    slide = lambda sec, a, b: bp(noise(r, sec), a, b) * np.hanning(int(sec * SR))
    x = add(np.zeros(int(.42 * SR)), click((1500, 2600, 4100)), .01, .8)
    x = add(x, slide(.16, 900, 4200), .04, .22)
    out["mag_out"] = add(x, bp(noise(r, .1), 200, 900) * np.exp(-t(.1) / .03), .2, .28)
    x = add(np.zeros(int(.42 * SR)), slide(.13, 700, 3600), .0, .24)
    x = add(x, click((1050, 1900, 3300), .016, .7), .12, 1.0)
    out["mag_in"] = add(x, sweep(210, 90, .09, .03) * np.exp(-t(.09) / .022), .12, .7)
    x = add(np.zeros(int(.5 * SR)), slide(.1, 1300, 6200), .0, .3)
    x = add(x, click((1700, 3000, 4900), .014, .8), .09, .7)
    out["bolt"] = add(x, click((1250, 2300, 3800), .018, 1.0), .2, 1.0)
    x = add(np.zeros(int(.6 * SR)), slide(.12, 500, 2600), .0, .45)
    x = add(x, click((760, 1500, 2700), .02, 1.0), .1, .9)
    x = add(x, slide(.1, 500, 2900), .2, .45)
    out["pump"] = add(x, click((900, 1750, 3100), .02, 1.0), .29, 1.0)
    out["shell"] = add(click((680, 1400, 2500), .02, .6, .2), slide(.08, 600, 2600), .02, .3)
    out["dry"] = click((2400, 3900, 5600), .006, .9, .09)
    out["ads"] = add(slide(.13, 300, 1900) * .5, click((1900, 3200), .006, .3, .05), .07, .16)
    case = np.zeros(int(.8 * SR))
    for at, g_ in ((.0, 1), (.13, .6), (.21, .4), (.26, .25), (.29, .16)):
        case = add(case, ring([4300 * r.uniform(.95, 1.08), 6900, 9800], .12, (.03, .02, .012), (.5, .4, .3), r), at, g_)
    out["case"] = case * .5
    for i in range(3):
        n = noise(r, .16)
        out[f"whip{i + 1}"] = add(np.zeros(int(.3 * SR)), hp(n, 1500) * np.exp(-t(.16) / .012), .0, 1.2) + 0
        out[f"whip{i + 1}"] = add(out[f"whip{i + 1}"], bp(n, 700 - i * 90, 2600) * np.exp(-t(.16) / .05) * np.linspace(1, .2, len(n)), .004, .5)
    x = lp(noise(r, .3), 3000) * np.exp(-t(.3) / .035)
    out["hit_dirt"] = add(x, sweep(180, 60, .12, .03) * np.exp(-t(.12) / .03), 0, .8)
    out["hit_metal"] = add(ring((1240, 2130, 3370, 5210), .5, (.09, .07, .05, .03), (.5, .5, .4, .3), r), hp(noise(r, .04), 2500) * np.exp(-t(.04) / .006), 0, 1)
    out["hit_weak"] = add(ring((620, 1510, 2840, 4400), .6, (.14, .1, .06, .03), (.7, .5, .4, .3), r), sweep(500, 80, .2, .05) * np.exp(-t(.2) / .06), 0, 1.1)
    out["hit_mark"] = ring((3100, 4650), .06, (.012, .008), (.6, .4), r)
    out["kill_mark"] = add(ring((1950, 2925, 3900), .32, (.07, .05, .04), (.6, .45, .3), r), ring((2600, 3900), .25, (.06, .04), (.6, .4), r), .07, .9)
    return out


# ---------------------------------------------------------------- machines
def servo(r, sec, f0, f1, rough=.35):
    """A geared motor turning: a buzz with sidebands, whine above it."""
    x = t(sec)
    f = np.interp(x, (0, sec * .3, sec), (f0, f1, f0 * .85))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = signal.sawtooth(p) * .5 + .4 * np.sin(p * 3.02) + .3 * np.sin(p * 7.1) * (1 + .5 * np.sin(p * .125))
    y = y * (1 + rough * r.standard_normal(len(x)) * .4)
    return bp(y, 180, 5200) * np.sin(np.pi * np.minimum(1, x / sec)) ** .5


def thud(r, deep, sec, metal, gain=.5):
    x = sweep(deep * 2.2, deep, sec, .03) * np.exp(-t(sec) / (sec * .22))
    x = add(x, lp(noise(r, sec), 1800) * np.exp(-t(sec) / .03), 0, .7)
    return add(x, ring([metal, metal * 1.71, metal * 2.63, metal * 3.9], sec, (sec * .3, sec * .2, .06, .04), (.5, .4, .3, .2), r), .002, gain)


def machines():
    o = {}
    for i in range(3):
        r = rng(f"skit{i}")
        x = lp(noise(r, .09), 1500) * np.exp(-t(.09) / .012) + .5 * sweep(260, 120, .09, .015) * np.exp(-t(.09) / .014)
        o[f"skitter_step{i + 1}"] = lp(add(x, ring([620 * r.uniform(.92, 1.08), 1040], .09, (.012, .008), (.3, .15), r), .001, .5), 2400)
        r = rng(f"ward{i}")
        x = thud(r, 52, .7, 310 * r.uniform(.94, 1.06))
        x = add(x, servo(r, .38, 95, 150), .0, .30)
        o[f"warden_step{i + 1}"] = add(x, hp(noise(r, .3), 2600) * np.hanning(int(.3 * SR)), .2, .10)      # hydraulics letting go
        r = rng(f"bast{i}")
        x = thud(r, 34, 1.5, 148 * r.uniform(.95, 1.05), .7)
        x = add(x, servo(r, .7, 48, 80), 0, .4)
        o[f"bastion_step{i + 1}"] = place(add(x, bp(noise(r, .9), 60, 420) * np.exp(-t(.9) / .25), .02, .7), "field", 1.4, 1.9)
    r = rng("drone")
    sec = 1.0                            # loops: whole cycles only
    x = t(sec)
    y = sum(g * signal.sawtooth(2 * np.pi * f * x + r.uniform(0, 6)) for f, g in ((96, .4), (98, .4), (101, .35), (95, .35), (192, .2), (290, .15)))
    y = lp(y, 2600) + .5 * np.sin(2 * np.pi * 1180 * x) * (.5 + .5 * np.sin(2 * np.pi * 24 * x)) * .3
    wash = bp(noise(r, sec), 500, 4200)
    k = int(.1 * SR)
    wash[:k] = wash[:k] * np.linspace(0, 1, k) + wash[-k:] * np.linspace(1, 0, k)
    o["drone_loop"] = y + wash * .22 * (1 + .3 * np.sin(2 * np.pi * 4 * x))
    def horn(name, notes, sec, growl, breath=.2):
        r = rng(name)
        y = np.zeros(int(sec * SR))
        for f, at, ln, g in notes:
            q = t(ln)
            vib = 1 + .012 * np.sin(2 * np.pi * 5.3 * q) * np.minimum(1, q / .3)
            bend = 1 + .10 * np.exp(-q / .05) - .05 * (q / ln) ** 3
            p = 2 * np.pi * np.cumsum(f * vib * bend) / SR
            z = np.tanh(2.6 * np.sin(p + growl * np.sin(p * .5)) + 1.2 * np.sin(p * 2.005) + .7 * np.sin(p * 3.01))
            z = z * np.minimum(1, q / .03) * np.minimum(1, (ln - q) / .14) + breath * bp(noise(r, ln), 300, 3000) * np.hanning(len(q))
            y = add(y, z, at, g)
        return y[:int(sec * SR)]
    o["skitter_alert"] = place(horn("sa", [(610, 0, .11, .7), (820, .12, .1, .7), (1100, .23, .22, .8)], .6, 1.4), "field", 1.2, .95)
    o["howler_cry"] = place(horn("hc", [(330, 0, .5, .8), (495, .34, 1.25, 1), (742, .55, 1.0, .5)], 1.9, 2.2, .5), "field", 2, 2.9)
    o["warden_alert"] = place(horn("wa", [(92, 0, .55, 1), (138, .42, .9, .9), (69, .42, .9, .8)], 1.5, 1.9, .3), "field", 1.6, 2.4)
    o["bastion_horn"] = place(horn("bh", [(41, 0, 2.3, 1), (61.5, .3, 2.0, .9), (82.6, .6, 1.7, .6), (123, .9, 1.3, .3)], 2.7, 2.6, .5), "field", 2.4, 4.2)
    o["drone_alert"] = place(horn("da", [(980, 0, .09, .7), (980, .13, .09, .7), (1470, .26, .16, .8)], .5, .8), "field", 1.1, .9)
    for i in range(2):                   # curious chirps while it looks around
        r = rng(f"chat{i}")
        y = np.zeros(int(.7 * SR))
        at = 0
        for _ in range(4 + i):
            ln = r.uniform(.04, .1)
            y = add(y, np.tanh(2 * sweep(r.uniform(300, 1500), r.uniform(300, 1700), ln, ln * .4)) * np.hanning(int(ln * SR)), at, .6)
            at += ln + r.uniform(.01, .06)
        o[f"machine_chatter{i + 1}"] = place(lp(y, 4200), "field", 1, .95)
    r = rng("mgun")
    for i in range(3):
        g = dict(deep=105 + i * 7, long=.030, crack=.7, cut=5200, act=.8, tail=1, clack=(800, 1500, 2600))
        b, q = blast(f"mgun{i}", g, 1)
        z = np.tanh(3 * sweep(900, 130, .12, .02)) * np.exp(-t(.12) / .03)
        o[f"machine_shot{i + 1}"] = place(add(add(b, z, 0, .55), action(g, q), 0, .4), "field", 1.1, 1.2)
    o["spinup"] = servo(rng("spin"), .95, 90, 760, .2) * np.linspace(.3, 1, int(.95 * SR))
    r = rng("zap")
    x = noise(r, .5) * (r.random(int(.5 * SR)) > .965)
    o["zap"] = place(drive(bp(np.convolve(x, np.exp(-np.arange(200) / 22)), 500, 9000)[:int(.5 * SR)] * np.exp(-t(.5) / .14), 3) + .5 * signal.square(2 * np.pi * 110 * t(.5)) * np.exp(-t(.5) / .1) * .4, "room", .6, .8)
    o["servo_die"] = place(add(servo(rng("die"), 1.2, 520, 60, .6) * np.linspace(1, .1, int(1.2 * SR)), o["zap"][:int(.5 * SR)], .1, .5), "field", 1, 1.9)
    r = rng("rocket")
    o["rocket"] = place(bp(noise(r, 1.0), 180, 3800) * np.minimum(1, t(1.0) / .02) * np.exp(-t(1.0) / .4) + .4 * sweep(420, 90, 1.0, .3) * np.exp(-t(1.0) / .3), "field", 1, 1.8)
    r = rng("leap")
    o["leap"] = add(servo(r, .22, 260, 900), hp(noise(r, .2), 1800) * np.exp(-t(.2) / .05), .02, .6)
    r = rng("clang")
    o["part_break"] = place(add(thud(r, 90, .8, 540, .9), ring((880, 1430, 2370, 3990, 6100), .8, (.2, .16, .1, .07, .04), (.6, .5, .5, .4, .3), r), .01, .9), "field", 1.2, 1.5)
    return o


def blasts():
    o = {}
    for name, deep, sec, dirt in (("explode_small", 58, 1.0, .5), ("explode_big", 36, 1.8, .8)):
        r = rng(name)
        x = t(sec)
        y = sweep(deep * 3.4, deep, sec, .05) * np.exp(-x / (sec * .16)) * 1.3
        y = y + lp(noise(r, sec), 6500) * np.exp(-(x / (sec * .05)) ** .6) + lp(noise(r, sec), 700) * np.exp(-x / (sec * .22)) * .9
        y = drive(y, 3)
        rain = hp(noise(r, sec), 2400) * (r.random(len(x)) > .985) * np.exp(-x / (sec * .4)) * np.minimum(1, x / .12)
        y = y + dirt * bp(np.convolve(rain, np.exp(-np.arange(60) / 9))[:len(x)], 900, 7000)
        o[name] = place(y, "field", 1.7, sec + 1.4)
        o[name + "_far"] = distant(y, 700, sec + 2.2)
        o[name + "_muffled"] = muffled(place(y, "room", 1.4, sec + .6), 300)
    return o


# ---------------------------------------------------------------- people, place, interface
def footsteps():
    """People's steps are Minecraft's own recordings, played by the client in time
    with its own feet: only heavier (a little lower) and calmer. Nothing is copied,
    the pack just names them again. Needs an installed game for the list."""
    for base in ("~/.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/assets", "~/.local/share/PrismLauncher/assets", "~/.minecraft/assets", "~/.gradle/caches/fabric-loom/assets"):
        base = pathlib.Path(base).expanduser()
        for idx in sorted(base.glob("indexes/*.json"), key=lambda q: q.stat().st_mtime, reverse=True):
            ent = json.loads(idx.read_text())["objects"].get("minecraft/sounds.json")
            f = ent and base / "objects" / ent["hash"][:2] / ent["hash"]
            if not f or not f.exists():
                continue
            out = {}
            for k, v in json.loads(f.read_text()).items():
                if not (k.startswith("block.") and k.endswith(".step")):
                    continue
                takes = []
                for q in v["sounds"]:
                    q = {"name": q} if isinstance(q, str) else dict(q)
                    for pitch in (.84, .90, .96):
                        takes.append({**q, "pitch": round(q.get("pitch", 1) * pitch, 3), "volume": round(q.get("volume", 1) * .72, 3)})
                out[k] = {**{x: v[x] for x in ("subtitle",) if x in v}, "replace": True, "sounds": takes}
            write_json(ROOT / "pack/assets/minecraft/sounds.json", out)
            return len(out)
    print("no installed game found: the pack's footsteps stay as they are")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def loops():
    o = {}
    def seam(y, k=.8):
        n = int(k * SR)
        w = np.sin(np.linspace(0, np.pi / 2, n))
        y = y.copy()
        y[:n] = y[:n] * w + y[-n:] * w[::-1]
        return y[:-n]
    def slow(r, sec, hz):
        k = int(sec * hz) + 4
        return np.interp(np.linspace(0, k - 1, int(sec * SR)), np.arange(k), r.uniform(0, 1, k))
    r = rng("wind")
    n, g = noise(r, 13), slow(r, 13, .5)
    y = lp(n, 420) * (.5 + g) + bp(n, 500, 900) * g ** 2 * .7 + bp(noise(r, 13), 1500, 2100) * g ** 4 * .3
    o["amb_wind"] = seam(y)
    r = rng("storm")
    n, g = noise(r, 13), slow(r, 13, .8)
    y = lp(n, 700) * (.7 + g) + bp(n, 650, 1300) * g ** 2 * 1.2 + hp(noise(r, 13), 3000) * (.12 + .1 * g)
    o["amb_storm"] = seam(y)
    r = rng("hub")
    x = t(13)
    y = sum(a * np.sin(2 * np.pi * f * x + r.uniform(0, 6)) for f, a in ((50, .5), (100, .3), (150, .12), (75.2, .18)))
    y = y + lp(noise(r, 13), 260) * .55
    for _ in range(9):                   # drips, a hammer, somebody's radio through a wall
        at = r.uniform(.5, 11)
        y = add(y, place(sweep(r.uniform(900, 1900), r.uniform(700, 1100), .05, .02) * np.exp(-t(.05) / .012), "hall", 2, 1.6), at, .5)[:len(x)]
    for q in range(3):
        for h in range(3):
            y = add(y, lp(place(ring((640, 1490, 2700), .2, (.05, .03, .02), (.5, .4, .3), r), "hall", 1.6, 1.6), 1700), 2 + q * 3.4 + h * .42, .4)[:len(x)]
    o["amb_hub"] = seam(y)
    r = rng("rain")
    n = hp(noise(r, 8), 1200) * .4 + bp(noise(r, 8) * (r.random(8 * SR) > .97), 1500, 7000) * 1.6
    o["amb_rain"] = seam(n)
    # what the surface sounds like from the hub: the war upstairs, through forty metres of rock
    r = rng("above")
    y = lp(noise(r, 13), 90) * .5
    for _ in range(5):
        y = add(y, muffled(place(blast("latch", GUNS["latch"], int(r.integers(1, 9)))[0], "valley", 1, 2), 170), r.uniform(.4, 10), 2.2)[:13 * SR]
    y = add(y, muffled(place(sweep(110, 32, 1.4, .1) * np.exp(-t(1.4) / .4), "valley", 1, 3), 120), 6.2, 3.2)[:13 * SR]
    o["amb_above"] = seam(y)
    return o


def interface():
    o = {}
    r = rng("ui")
    def tone(fs, sec, d, shape=np.sin):
        return sum(g * shape(2 * np.pi * f * t(sec)) for f, g in fs) * np.exp(-t(sec) / d) * np.minimum(1, t(sec) / .002)
    o["ui_click"] = add(tone(((1900, .5), (2850, .2)), .05, .009), bp(noise(r, .02), 2000, 8000) * np.exp(-t(.02) / .003), 0, .4)
    o["ui_buy"] = add(tone(((880, .5), (1320, .3)), .22, .06), tone(((1320, .5), (1980, .3)), .3, .08), .075)
    o["ui_deny"] = add(tone(((220, .5), (233, .5)), .13, .05, signal.square), tone(((185, .5), (196, .5)), .2, .07, signal.square), .11) * .5
    o["ui_open"] = bp(noise(r, .18), 400, 3500) * np.hanning(int(.18 * SR)) * .6 + tone(((440, .3), (660, .3)), .18, .06)
    o["quest_done"] = place(sum_at([(523.25, 0), (659.25, .11), (783.99, .22), (1046.5, .33)], lambda f: tone(((f, .5), (f * 2, .2), (f * 3, .1)), .7, .2)), "hall", 1, 1.9)
    o["loot_open"] = add(thud(r, 95, .4, 720, .35), bp(noise(r, .3), 600, 3800) * np.hanning(int(.3 * SR)), .05, .5)
    o["loot_search"] = bp(noise(r, .34) * (.3 + (r.random(int(.34 * SR)) > .97) * 3), 500, 4200) * np.hanning(int(.34 * SR))
    o["pickup"] = add(bp(noise(r, .12), 500, 3600) * np.hanning(int(.12 * SR)), tone(((1100, .3), (1650, .2)), .1, .03), .03, .5)
    o["cloth"] = bp(noise(r, .4), 300, 2600) * np.hanning(int(.4 * SR)) * (.6 + .4 * np.sin(2 * np.pi * 9 * t(.4)))
    o["heal"] = add(hp(noise(r, .5), 2500) * np.exp(-t(.5) / .16) * .5, tone(((392, .3), (588, .2)), .5, .18), .05)
    o["shield_up"] = np.tanh(2 * sweep(180, 900, .55, -.35 if False else .3)) * np.hanning(int(.55 * SR)) * .4 + tone(((1240, .2),), .55, .3)
    o["shield_break"] = add(ring((1900, 2870, 4310, 6200, 7900), .6, (.12, .1, .08, .05, .03), (.5, .5, .4, .4, .3), r), hp(noise(r, .3), 2000) * np.exp(-t(.3) / .05), 0, 1.0)
    o["hurt"] = add(sweep(170, 55, .25, .04) * np.exp(-t(.25) / .06), lp(noise(r, .2), 1500) * np.exp(-t(.2) / .03), 0, .8)
    hb = np.zeros(int(.9 * SR))
    for at, g in ((0, 1), (.21, .7)):
        hb = add(hb, sweep(95, 38, .2, .04) * np.exp(-t(.2) / .06), at, g)
    o["heartbeat"] = lp(hb[:int(.9 * SR)], 190)
    o["ear_ring"] = sum(g * np.sin(2 * np.pi * f * t(3.2)) for f, g in ((3900, .5), (4120, .3), (5870, .2))) * np.exp(-t(3.2) / 1.1) * np.minimum(1, t(3.2) / .05) * .5
    # the lift
    x = t(3.2)
    siren = signal.sawtooth(2 * np.pi * np.cumsum(300 + 160 * (.5 - .5 * np.cos(2 * np.pi * x / 1.6))) / SR)
    o["lift_siren"] = place(lp(siren, 2400) * .5 * np.minimum(1, (3.2 - x) / .3), "field", 2.2, 4.3)
    m = servo(rng("lift"), 4.2, 42, 70, .5) + lp(noise(r, 4.2), 300) * .6
    for i in range(9):
        m = add(m, thud(rng(f"l{i}"), 60, .4, 380, .6), .25 + i * .42, .5)[:int(4.2 * SR)]
    o["lift_move"] = place(m, "hall", .8, 5)
    o["lift_door"] = place(add(add(servo(rng("door"), 1.2, 60, 120, .5), hp(noise(r, .5), 2200) * np.exp(-t(.5) / .15), 0, .6), thud(r, 44, 1.0, 260, .9), 1.05, 1.3), "hall", 1, 3)
    o["lift_ready"] = place(sum_at([(440, 0), (554.37, .16), (659.25, .32)], lambda f: tone(((f, .5), (f * 2.01, .25)), .5, .2, signal.square)) * .5, "field", 1.4, 1.9)
    o["thunder"] = distant(add(lp(noise(r, 2.6), 900) * np.exp(-t(2.6) / .7) * (.6 + .6 * np.interp(t(2.6), np.linspace(0, 2.6, 14), r.uniform(0, 1.5, 14))), sweep(90, 30, 1.5, .2) * np.exp(-t(1.5) / .5), 0, 1), 1200, 4.6)
    o["flare"] = place(hp(noise(r, 1.4), 900) * np.exp(-t(1.4) / .5) * np.minimum(1, t(1.4) / .01) * .6 + sweep(700, 2200, 1.4, .5) * np.exp(-t(1.4) / .4) * .3, "field", 1.4, 2.4)
    # a slow minor pad for the end of a raid, good or bad
    for name, ch in (("sting_win", (196, 246.94, 293.66, 392)), ("sting_lose", (110, 130.81, 164.81, 207.65))):
        x = t(4)
        y = sum(np.sin(2 * np.pi * f * x + .6 * np.sin(2 * np.pi * f * 2 * x)) + .5 * np.sin(2 * np.pi * f * 1.004 * x) for f in ch)
        o[name] = place(lp(y, 2600) * np.minimum(1, x / .25) * np.exp(-x / 1.5), "hall", 1.6, 5.5)
    return o


def sum_at(notes, f):
    out = np.zeros(1)
    for n, at in notes:
        out = add(out, f(n), at)
    return out


# ---------------------------------------------------------------- writing
def level(name):
    """Peak each clip is stored at: what sets loudness is the plot, this keeps families even."""
    for k, v in (("amb_", .5), ("ui_", .5), ("skitter_step", .5), ("drone_loop", .55), ("ear_ring", .35), ("hit_mark", .55), ("case", .4), ("cloth", .4), ("loot_search", .5), ("ads", .35)):
        if name.startswith(k):
            return v
    return .95


def write(job):
    name, x = job
    x = fade(norm(np.nan_to_num(np.asarray(x, float)), level(name)), .03 if not name.startswith(("amb_", "drone_loop")) else .001, .0002)
    p = OUT / f"{name}.ogg"
    p.parent.mkdir(parents=True, exist_ok=True)
    raw = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    q = "3" if name.startswith("amb_") else "5"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", q, str(p)], input=raw, check=True)
    return name, len(x) / SR, p.stat().st_size


def gun_job(a):
    name, take = a
    return {f"{name}_{v}{take}": x for v, x in gun(name, take).items()}


def group(f):
    return f()


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    if not only:
        for old in OUT.glob("*.ogg"):
            old.unlink()
    print(footsteps(), "footstep events")
    clips = {}
    with concurrent.futures.ProcessPoolExecutor() as pool:
        for d in pool.map(gun_job, [(g, k) for g in GUNS for k in (1, 2, 3)]):
            clips.update(d)
        for d in pool.map(group, [reload_parts, machines, blasts, loops, interface]):
            clips.update(d)
        # what carries: machines and handling heard through walls and from a long way off
        for k in [k for k in clips if k.startswith(("warden_", "bastion_", "howler_", "skitter_alert", "machine_shot", "drone_alert", "part_break", "lift_siren", "rocket"))]:
            clips[f"{k}_far"] = distant(clips[k], 1100, min(3.4, len(clips[k]) / SR + 1.2))
            clips[f"{k}_muffled"] = muffled(clips[k], 340)
        for k in ("drone_loop", "amb_wind", "amb_storm", "amb_rain"):
            clips[f"{k}_muffled"] = muffled(clips[k], 300)
        clips = {k: v for k, v in clips.items() if only in k}
        done = list(pool.map(write, clips.items()))
    # families: name1, name2, name3 are takes of one event
    events = {}
    for name in sorted(p.stem for p in OUT.glob("*.ogg")):
        base = name
        for suffix in ("_far", "_muffled", ""):
            if suffix and name.endswith(suffix):
                base = name[:-len(suffix)]
                break
        else:
            suffix = ""
        fam = base.rstrip("0123456789") + suffix
        ent = {"name": f"ll:{name}", "attenuation_distance": 16}
        if name.startswith("amb_"):
            ent["stream"] = True
        events.setdefault(fam, []).append(ent)
    (OUT.parent / "sounds.json").write_text(json.dumps({k: {"sounds": v} for k, v in sorted(events.items())}, indent=1) + "\n")
    print(f"{len(done)} clips, {sum(d[1] for d in done):.0f} s, {sum(d[2] for d in done) / 1e6:.2f} MB, {len(events)} events")


if __name__ == "__main__":
    main()
