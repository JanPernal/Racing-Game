# The regions of the owner's sketch, in pixels of docs/reference/roads.jpg (the biome sketch is 1.365 times smaller and shifted).
import numpy as np
from plan import W
B = lambda x, y: (175 + (x - 517) * 1.361, 85 + (y - 180) * 1.37)   # biome sketch -> road sketch
NAMES = ['city', 'modern', 'suburb', 'coast', 'nature', 'tradition', 'hills', 'alps', 'sea']
CITY, MODERN, SUBURB, COAST, NATURE, TRAD, HILLS, ALPS, SEA = range(9)
P = lambda s: [B(*map(float, q.split(','))) for q in s.split()]
SHORE = P('657,60 657,172 672,215 674,262 632,302 607,350 580,388 600,425 640,470 648,498 698,503 684,545 688,570 678,605 660,606 627,615 668,660 668,708 700,722 735,745 752,772 750,790 731,812 797,848 750,900 750,925 765,940 742,968 697,985 692,1010 700,1022 692,1045 685,1080 680,1240')
LAND = SHORE + [B(1500, 1240), B(1500, 60)]
LAKE = P('830,398 855,372 880,375 890,400 888,425 905,465 895,495 878,535 885,572 870,600 850,608 845,590 832,570 797,560 797,530 812,480 808,440 825,420')
AREAS = [                                         # painted in this order
    (ALPS, [(-200, -200), (1700, -200), (1700, 1700), (-200, 1700)]),
    (NATURE, P('775,230 812,205 880,190 930,215 975,200 1010,215 1060,235 1090,250 1090,290 1130,310 1100,345 1010,360 985,378 960,330 900,320 838,283 800,275')),
    (TRAD, P('1190,240 1230,235 1290,250 1310,290 1325,330 1325,470 1350,540 1364,600 1400,620 1400,790 1310,765 1270,745 1245,700 1160,630 1045,590 1040,560 1150,500 1128,460 1125,360 1130,320 1160,330')),
    (HILLS, P('838,283 900,315 960,330 990,390 1015,355 1060,365 1125,360 1125,460 1155,490 1120,520 1040,550 975,550 965,515 930,515 905,470 890,430 890,380 850,370 850,390 820,390 792,330')),
    (HILLS, P('1275,755 1310,765 1400,790 1400,1240 1305,1240 1300,1060 1278,1020 1295,960 1280,910 1245,860 1265,830 1255,800')),
    (COAST, P('560,60 657,172 720,205 775,230 800,275 838,283 792,330 820,390 830,400 805,430 765,480 705,480 648,498 500,500 500,60')),
    (NATURE, P('560,503 705,480 735,515 738,580 775,655 840,700 822,750 790,770 797,848 700,860 600,740 560,620')),
    (COAST, P('790,745 822,750 865,800 865,880 848,930 872,990 875,1240 600,1240 640,960 797,848')),
    (SUBURB, P('705,480 765,480 805,430 830,400 890,380 905,465 930,515 965,515 975,560 980,600 930,650 925,690 895,690 895,715 845,730 840,700 775,655 738,580 735,515')),
    (SUBURB, P('965,755 1000,825 1030,908 1100,895 1125,940 1165,995 1230,955 1280,910 1295,960 1278,1020 1300,1060 1305,1240 875,1240 872,990 848,930 865,885 950,800')),
    (SUBURB, P('1170,630 1200,580 1240,575 1258,485 1295,490 1300,540 1288,600 1290,660 1243,690 1245,630 1180,645')),
    (MODERN, P('840,700 850,728 895,715 895,690 920,690 925,715 960,745 950,790 910,815 870,890 860,885 865,800 822,750')),
    (CITY, P('975,555 1010,545 1045,560 1045,590 1160,630 1245,622 1235,715 1275,750 1265,830 1245,860 1280,910 1230,955 1165,995 1125,940 1100,895 1030,908 1000,825 965,800 960,745 925,715 930,650 985,605'))]
def inside(poly, x, y):                           # even-odd, arrays
    r = np.zeros(np.shape(x), bool); n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def ids(x, z):                                    # region number for world coordinates
    px, py = np.asarray(x) / 5. + 735, np.asarray(z) / 5. + 728; o = np.full(np.shape(px), ALPS, np.uint8)
    for k, poly in AREAS: o[inside(poly, px, py)] = k
    o[~inside(LAND, px, py)] = SEA; return o
def lake(x, z): return inside(LAKE, np.asarray(x) / 5. + 735, np.asarray(z) / 5. + 728)
_g = None
def region(x, z):                                 # how dense local streets are
    global _g
    if _g is None: a = np.arange(-3584, 3584, 16.) + 8; X, Z = np.meshgrid(a, a); _g = ids(X, Z); _g[lake(X, Z)] = SEA; wet = _g == SEA; _g[wet | np.roll(wet, 3, 0) | np.roll(wet, -3, 0) | np.roll(wet, 3, 1) | np.roll(wet, -3, 1)] = SEA
    i, j = int((x + 3584) // 16), int((z + 3584) // 16)
    if not (0 <= i < 448 and 0 <= j < 448) or z > 3060 or z < -2820: return None
    return {CITY: (92, 70), MODERN: (84, 60), SUBURB: (104, 70), COAST: (118, 60)}.get(int(_g[j, i]))
def land(x, z):                                   # where a mountain road may run: any dry land
    region(0, 0); i, j = int((x + 3584) // 16), int((z + 3584) // 16); return 0 <= i < 448 and 0 <= j < 448 and max(abs(x), abs(z)) < 3400 and int(_g[j, i]) != SEA
def open_(x, z):                                  # where a street may run on beyond the built-up area: dry land that is not high mountains
    region(0, 0); i, j = int((x + 3584) // 16), int((z + 3584) // 16); return 0 <= i < 448 and 0 <= j < 448 and -2820 <= z <= 3060 and int(_g[j, i]) not in (SEA, ALPS)
