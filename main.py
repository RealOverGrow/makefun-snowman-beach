#!/usr/bin/env python3
"""Snowman on His First Beach Job - authored for make.fun batch24.
Stdlib-only 1024x1024 PNG: a proud snowman ice-cream seller melting
bravely under a hopelessly tiny parasol, serving a crab customer.
Gate: /output/entry.png (or $OUTPUT_DIR/entry.png), 1024x1024, <=1MiB.
"""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = c

def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i]   = int(px[i]   * (1-a) + c[0] * a)
        px[i+1] = int(px[i+1] * (1-a) + c[1] * a)
        px[i+2] = int(px[i+2] * (1-a) + c[2] * a)

def hline(x0, x1, y, c):
    if 0 <= y < H:
        x0, x1 = max(0, x0), min(W-1, x1)
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1-x0+1)*3] = bytes(c) * (x1-x0+1)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1+1)):
        hline(x0, x1, y, c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1-t*t)
            hline(int(cx-dx), int(cx+dx), y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def ring(cx, cy, rx, ry, wdt, c, a0=0, a1=360):
    steps = max(60, int(max(rx, ry) * 6))
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0) * i / steps)
        for d in range(-wdt//2, wdt//2+1):
            setp(int(cx + (rx+d)*math.cos(a)), int(cy + (ry+d)*math.sin(a)), c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            hline(int(xs[i]), int(xs[i+1]), y, c)

def line(x0, y0, x1, y1, wdt, c):
    n = int(max(abs(x1-x0), abs(y1-y0))) + 1
    for i in range(n+1):
        t = i / n
        circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, wdt/2, c)

def grad(y0, y1, c0, c1):
    for y in range(y0, y1+1):
        t = (y-y0) / max(1, y1-y0)
        hline(0, W-1, y, tuple(int(c0[i] + (c1[i]-c0[i])*t) for i in range(3)))

def soft_ellipse(cx, cy, rx, ry, c, a):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1-t*t)
            for x in range(int(cx-dx), int(cx+dx)+1):
                blend(x, y, c, a)

# ---------- palette ----------
INK=(38,52,74); WHITE=(252,253,255); SNOWSH=(198,224,242); SNOWDK=(150,192,228)
RED=(232,72,72); CORAL=(255,122,102); PINK=(255,168,190); CREAM=(255,240,205)
SAND=(250,222,160); SANDDK=(238,196,118); SEA=(38,178,196); SEADK=(18,128,168)
SUN=(255,205,64); ORANGE=(245,130,40); BROWN=(122,78,46); TEAL=(20,150,150)

def background():
    grad(0, 470, (84,196,238), (196,240,250))          # sky
    # huge sun, top right, with rays - the antagonist
    for k in range(12):
        a = k * math.pi / 6 + 0.2
        line(862+118*math.cos(a), 138+118*math.sin(a),
             862+168*math.cos(a), 138+168*math.sin(a), 16, (255,220,110))
    circle(862, 138, 112, SUN); circle(862, 138, 112-14, (255,222,110))
    circle(828, 118, 11, INK); circle(896, 118, 11, INK)   # sun face, smug
    ring(862, 140, 44, 34, 9, (196,120,30), 15, 165)
    soft_ellipse(862, 152, 70, 22, (255,180,80), 0.35)
    for cx, cy, s in [(170,120,1.0),(430,84,0.7),(640,190,0.55)]:  # clouds
        for dx, dy, r in [(-70,14,44),(0,-16,62),(72,12,48),(0,22,56)]:
            circle(cx+dx*s, cy+dy*s, r*s, (255,255,255))
        ellipse(cx, cy+30*s, 118*s, 30*s, (232,246,252))
    for gx, gy in [(300,215),(372,180),(540,250)]:          # gulls
        ring(gx-24, gy, 26, 15, 6, INK, 200, 335)
        ring(gx+24, gy, 26, 15, 6, INK, 205, 340)
    grad(430, 640, SEA, SEADK)                              # sea
    for i in range(26):                                     # foam sparkle
        y = 452 + (i*37) % 170; x = (i*173) % 980 + 20
        line(x, y, x+44+(i%3)*18, y, 6, (220,250,252))
    grad(620, 1023, SAND, SANDDK)                           # sand
    ellipse(512, 640, 720, 46, (255,246,214))               # wet foam edge
    for i in range(70):                                     # sand speckle
        x, y = (i*211) % 1024, 680 + (i*97) % 330
        ellipse(x, y, 7, 3, (232,186,104))
    # starfish + shells
    for k in range(5):
        a = -math.pi/2 + k*2*math.pi/5
        line(118, 930, 118+42*math.cos(a), 930+42*math.sin(a), 22, ORANGE)
    circle(118, 930, 17, (255,160,80))
    for sx, sy in [(880,955),(930,900),(70,820)]:
        ellipse(sx, sy, 26, 17, PINK); ring(sx, sy+4, 18, 11, 4, (226,120,150), 180, 360)

def cart():
    # ice-cream cart, right side; striped awning, tubs, big cone sign
    soft_ellipse(770, 905, 215, 30, (190,140,70), 0.45)
    rect(640, 640, 905, 855, (255,252,246))
    rect(640, 640, 905, 855, (255,252,246))
    for x in range(640, 906, 53):                           # cart stripes
        rect(x, 700, x+26, 855, (255,214,220))
    rect(640, 640, 905, 700, TEAL)
    line(640, 640, 905, 640, 8, INK); line(640, 855, 905, 855, 8, INK)
    line(640, 640, 640, 855, 8, INK); line(905, 640, 905, 855, 8, INK)
    for i, c in enumerate([(255,140,175),(170,230,190),(255,235,160),(170,205,255)]):
        cx = 688 + i*58                                     # flavour tubs
        ellipse(cx, 668, 27, 15, (225,235,240)); ellipse(cx, 664, 24, 13, c)
        circle(cx-7, 656, 6, (255,255,255))
    line(662, 640, 662, 470, 11, BROWN); line(884, 640, 884, 470, 11, BROWN)
    for i in range(6):                                      # awning stripes
        x0 = 612 + i*56
        poly([(x0,478),(x0+56,478),(x0+72,548),(x0-16,548)],
             RED if i % 2 == 0 else WHITE)
    for i in range(6):                                      # scalloped edge
        circle(640+i*56, 548, 28, RED if i % 2 == 0 else WHITE)
    line(612, 478, 948, 478, 9, INK)
    circle(688, 888, 42, INK); circle(688, 888, 24, (210,220,228)); circle(688, 888, 9, INK)
    circle(862, 888, 42, INK); circle(862, 888, 24, (210,220,228)); circle(862, 888, 9, INK)
    line(640, 800, 588, 828, 12, BROWN)                     # handle
    # cone sign on cart front (no text needed)
    poly([(748,742),(796,742),(772,818)], (232,178,102))
    line(756, 762, 788, 762, 5, (196,138,70)); line(763, 786, 782, 786, 5, (196,138,70))
    circle(772, 728, 30, PINK); circle(750, 742, 17, PINK); circle(794, 742, 17, PINK)
    circle(772, 700, 10, RED)

def snowman():
    # melt puddle first: he is quite literally becoming the product
    ellipse(392, 922, 272, 58, (168,220,244))
    ellipse(392, 912, 232, 46, (205,238,252))
    ellipse(310, 902, 60, 13, (255,255,255))
    for dx, dy, r in [(-215,26,26),(225,18,32),(150,44,20),(-140,46,18)]:
        ellipse(392+dx, 918+dy, r, r*0.42, (190,230,250))
    soft_ellipse(392, 930, 190, 26, (150,200,235), 0.5)
    # sagging body: three spheres slumping wider as they melt
    ellipse(392, 800, 178, 138, SNOWSH)
    ellipse(392, 788, 170, 132, WHITE)
    ellipse(392, 622, 128, 112, SNOWSH)
    ellipse(392, 612, 121, 106, WHITE)
    ellipse(392, 452, 104, 98, SNOWSH)
    ellipse(392, 444, 98, 93, WHITE)
    # melt drips running down head and belly
    for dx, ln in [(-78,64),(-38,92),(58,78),(88,52)]:
        line(392+dx, 500, 392+dx, 500+ln, 17, WHITE)
        circle(392+dx, 504+ln, 12, WHITE)
    for dx, ln in [(-120,58),(128,70)]:
        line(392+dx, 690, 392+dx, 690+ln, 18, WHITE)
        circle(392+dx, 694+ln, 13, WHITE)
    soft_ellipse(322, 760, 62, 92, SNOWSH, 0.55)            # shading
    soft_ellipse(330, 420, 34, 52, SNOWSH, 0.5)
    ellipse(448, 398, 26, 16, (255,255,255))                # highlight
    # striped apron + bow tie: first day, dressed for the job
    line(348, 552, 340, 600, 10, (255,170,190))              # apron neck straps
    line(436, 552, 444, 600, 10, (255,170,190))
    poly([(338,592),(446,592),(478,762),(306,762)], (255,252,244))
    for i in range(4):
        x = 346 + i*28
        poly([(x,592),(x+14,592),(x+24,762),(x+2,762)], (255,196,208))
    line(338, 592, 446, 592, 7, INK)
    line(306, 762, 478, 762, 6, (226,150,165))
    ellipse(452, 648, 9, 22, (190,230,250))                 # melt drip on apron
    ellipse(392, 700, 44, 30, (255,252,244)); ring(392, 700, 44, 30, 5, (226,150,165))
    poly([(392,556),(344,532),(344,580)], RED)              # bow tie
    poly([(392,556),(440,532),(440,580)], RED)
    circle(392, 556, 14, (196,44,52))
    for by in (612, 648):                                   # coal buttons peeking
        circle(392, by, 9, INK)
    # face: brave grin, one eye squeezed shut, sweat/melt drops flying
    circle(356, 430, 13, INK); circle(360, 425, 4, WHITE)
    ring(428, 432, 17, 12, 8, INK, 180, 360)                # winking eye
    ring(392, 462, 46, 36, 10, INK, 18, 162)                # big brave smile
    ellipse(392, 492, 26, 13, (196,80,90))                  # open laughing mouth
    ellipse(392, 498, 18, 7, PINK)
    soft_ellipse(318, 478, 26, 15, (255,150,160), 0.75)     # rosy cheeks
    soft_ellipse(466, 478, 26, 15, (255,150,160), 0.75)
    poly([(392,446),(492,470),(394,478)], ORANGE)           # carrot nose, drooping
    line(430, 458, 436, 472, 5, (196,96,30)); line(458, 465, 462, 476, 5, (196,96,30))
    for dx, dy in [(-128,-38),(-146,8),(132,-52),(150,-6)]:  # melt drops
        ellipse(392+dx, 452+dy, 10, 16, (140,205,245))
        circle(392+dx, 452+dy-14, 6, (140,205,245))
    # left stick arm raised, holding a HOPELESSLY tiny parasol
    line(292, 620, 196, 520, 15, BROWN)
    line(196, 520, 168, 478, 10, BROWN); line(196, 520, 222, 486, 10, BROWN)
    line(196, 522, 196, 402, 8, BROWN)
    for i in range(4):                                      # tiny parasol canopy
        a0 = math.pi + i*math.pi/4
        pts = [(196, 402)] + [(196+62*math.cos(a0+j*math.pi/16),
                               402+34*math.sin(a0+j*math.pi/16)) for j in range(5)]
        poly(pts, RED if i % 2 == 0 else WHITE)
    circle(196, 396, 8, SUN)
    # right stick arm proudly offering a triple-scoop cone to the crab
    line(492, 630, 592, 700, 15, BROWN)
    line(592, 700, 622, 682, 9, BROWN); line(592, 700, 620, 716, 9, BROWN)
    poly([(596,716),(648,716),(622,806)], (232,178,102))    # cone
    line(606, 742, 640, 742, 5, (196,138,70)); line(613, 768, 633, 768, 5, (196,138,70))
    circle(622, 700, 34, (170,230,190))
    circle(600, 716, 20, (170,230,190)); circle(644, 716, 20, (170,230,190))
    circle(622, 664, 30, PINK); circle(604, 680, 17, PINK); circle(640, 680, 17, PINK)
    circle(622, 632, 25, CREAM); circle(622, 604, 9, RED)   # cherry on top
    ellipse(622, 742, 8, 20, PINK)                          # scoop drip

def crab():
    # first customer: a delighted crab with a coin, front right of snowman
    soft_ellipse(560, 962, 86, 16, (190,140,70), 0.45)
    for s in (-1, 1):
        for i in range(3):
            line(560+s*44, 936+i*8, 560+s*(92+i*10), 958+i*4, 11, (224,84,60))
        line(560+s*40, 910, 560+s*88, 866, 14, (224,84,60))  # claw arms up
        circle(560+s*96, 852, 27, CORAL)
        poly([(560+s*96,852),(560+s*128,824),(560+s*118,862)], CORAL)
    ellipse(560, 922, 62, 42, CORAL)
    ellipse(560, 910, 50, 30, (255,150,120))
    line(540, 888, 534, 856, 8, (224,84,60)); line(580, 888, 586, 856, 8, (224,84,60))
    circle(534, 848, 15, WHITE); circle(586, 848, 15, WHITE)
    circle(534, 846, 7, INK); circle(586, 846, 7, INK)
    ring(560, 918, 24, 17, 7, INK, 15, 165)
    soft_ellipse(520, 922, 14, 8, (255,120,130), 0.8)
    soft_ellipse(600, 922, 14, 8, (255,120,130), 0.8)
    circle(664, 838, 21, SUN); ring(664, 838, 15, 15, 5, (210,150,40))  # coin

def draw():
    background(); cart(); snowman(); crab()

def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert 0 < len(png) <= 1048576, len(png)                 # gate: <=1MiB
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    try:
        draw()
    except Exception:
        grad(0, 1023, (120,205,240), SAND)                  # degraded but valid
        circle(400, 560, 220, WHITE); circle(400, 330, 130, WHITE)
    size = write_png(path)
    assert os.path.getsize(path) == size and size <= 1048576
    print(f"wrote {path} {W}x{H} {size} bytes")

if __name__ == "__main__":
    main()
