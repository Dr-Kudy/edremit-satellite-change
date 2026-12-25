"""Draw the portfolio plates from measured RGB arrays and recorded annual medians."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "figures"
OUT.mkdir(exist_ok=True, parents=True)
ink, pale, gold, aqua = "#102932", "#c1d3d2", "#ffc45a", "#78e0ca"
paper, rust, teal = "#f7f6f0", "#9e431f", "#00665c"


def read(name):
    with (ROOT / name).open() as stream:
        return list(csv.DictReader(stream))


locations = {r["site"]: (int(r["row"]), int(r["col"])) for r in read("data/sites.csv")}
annual = read("results/annual.csv")
sheet = plt.imread(ROOT / "data/panels.png")
tracks = (36, 131)
years = (2018, 2021, 2024, 2026)


def plate(width, height, color):
    global fig, W, H
    W, H = width, height
    fig = plt.figure(figsize=(W/100, H/100), dpi=100, facecolor=color)


def text(x, y, s, px, color, bold=False, family="DejaVu Sans", align="left"):
    fig.text(x/W, 1-y/H, s, fontsize=px*.72, color=color, va="center", ha=align,
             family=family, weight="bold" if bold else "normal")


def axes(x, y, w, h):
    return fig.add_axes([x/W, 1-(y+h)/H, w/W, h/H])


def panel(site, yr, x, y, size):
    j, i = list(locations).index(site), years.index(yr)
    ax = axes(x, y, size, size)
    ax.imshow(sheet[66*j:66*j+66, 66*i:66*i+66], interpolation="nearest")
    for c, lw in ((ink, 4), (gold, 2)):
        ax.add_patch(Rectangle((29.5, 29.5), 6, 6, fc="none", ec=c, lw=lw))
    ax.axis("off")


def linechart(name, x, y, w, h, dark=False):
    ax = axes(x, y, w, h)
    ax.set_facecolor("none")
    color = pale if dark else ink
    strokes = (aqua, gold) if dark else (teal, rust)
    for j, t in enumerate(tracks):
        values = [float(r["vs_2018_db"]) for r in annual if r["site"] == name and int(r["track"]) == t]
        ax.plot(range(2018, 2027), values, color=strokes[j], lw=2.7, ls="--" if j else "-",
                marker="s" if j else "o", ms=6.3, markeredgewidth=1, markeredgecolor=ink if dark else paper)
    for v in ([0, 3, 6] if dark else [0, 3, 9, 15]):
        ax.axhline(v, color=color, alpha=.6 if v == 3 else .24, lw=1.05, zorder=0,
                   ls=":" if v == 3 else "-")
    ax.set(xticks=range(2018, 2027, 2), xlim=(2017.8, 2026.2), ylim=(-1.5, 7.6) if dark else (-3, 16))
    ax.set_yticks([0, 3, 6] if dark else [0, 3, 9, 15])
    ax.tick_params(colors=color, length=0, pad=6, labelsize=13)
    ax.spines[:].set_visible(False)


def cover():
    plate(1600, 880, ink)
    text(48, 48, "EDREMIT GULF     /     TÜRKİYE                                   2018 – 2026", 21, aqua, True)
    text(48, 116, "Where does the signal persist?", 58, "white", family="DejaVu Serif")
    text(48, 175, "Seven 60 m cells meet the optical and radar criteria. Three withstand both follow-up checks.", 25, pale)
    ax = axes(48, 222, 987, 498)
    ax.imshow(plt.imread(ROOT / "data/overview.jpg"))
    ax.axis("off")
    for name, dx, dy in (("01",-50,48), ("02",38,44), ("03",-47,36), ("04b",55,-47), ("05",-54,-24)):
        r, c = locations[name]
        x, y = 3*c+1, 3*r+1
        color = gold if name in ("02", "03", "04b") else "white"
        ax.plot([x, x+dx], [y, y+dy], color=ink, lw=4)
        ax.plot([x, x+dx], [y, y+dy], color=color, lw=2)
        ax.scatter(x, y, s=115, c=color, edgecolor=ink, lw=1.6, zorder=4)
        ax.text(x+dx, y+dy, name, color=ink, fontsize=15, weight="bold", va="center", ha="center",
                bbox=dict(boxstyle="round,pad=.29", fc=color, ec=ink, lw=1.5))
    ax.plot([29,129], [467,467], color="white", lw=3)
    ax.text(29,454,"2 km", color="white", fontsize=14, weight="bold")
    ax.text(26,38,"↑ N", fontsize=15, color="white", weight="bold")
    text(48, 758, "Five groups  /  04b marks the three-cell group", 22, "white", True)
    text(48, 796, "Gold labels mark priority sites. Symbols are enlarged for visibility.", 20, gold)
    text(1080, 235, "04b   /   660 m across", 25, gold, True)
    for yr, x in [(2018,1080),(2026,1324)]:
        panel("04b", yr, x, 267, 228)
        text(x, 518, f"August {yr}", 20, "white", True)
    text(1080, 572, "August VV change from 2018  ·  dB", 22, "white", True)
    linechart("04b", 1110, 597, 429, 131, True)
    text(1080, 794, "●  Descending", 20, aqua, True)
    text(1324, 794, "■  Ascending", 20, gold, True)
    text(48, 847, "Contains modified Copernicus Sentinel data 2018–2026 · Sentinel-2 Aug 2026 · EPSG:32635 · Sentinel-1 RTC · Catalyst / Microsoft · CC BY 4.0", 17, pale)
    text(1552, 847, "Exploratory", 17, gold, True, align="right")
    fig.savefig(OUT/"edremit.jpg", pil_kwargs={"quality": 94, "optimize": True, "subsampling": 0})
    plt.close(fig)


def comparisons():
    plate(1600, 1120, paper)
    text(44, 56, "Similar optical changes, different radar histories", 49, ink, family="DejaVu Serif")
    text(44, 118, "August Sentinel-2 medians   /   660 × 660 m   /   yellow box 60 m   /   north up", 22, ink)
    for j, yr in enumerate(years):
        text(44+j*247, 172, str(yr), 24, ink, True)
    text(1050, 132, "August VV change from 2018  ·  dB", 23, ink, True)
    text(1050, 172, "●  Descending", 21, teal, True)
    text(1290, 172, "■  Ascending", 21, rust, True)
    for k, (site, title) in enumerate([("04b","Both tracks stay at least 3 dB above 2018 from 2022 onwards."),
                                       ("05","The descending track exceeds the threshold by only 0.01 dB in 2026."),
                                       ("K1","Both tracks fall in 2026 despite an optical match in both seasons.")]):
        y = 201+295*k
        for j, yr in enumerate(years):
            panel(site, yr, 44+j*247, y, 230)
        linechart(site, 1092, y+6, 445, 192)
        text(44, y+256, site, 23, rust if k==1 else teal, True)
        text(142, y+256, title, 22, ink)
    text(44, 1092, "Contains modified Copernicus Sentinel data 2018–2026. Sentinel-1 RTC VV processed by Catalyst, hosted by Microsoft (CC BY 4.0).", 17, ink)
    fig.savefig(OUT/"comparisons.jpg", pil_kwargs={"quality": 93, "optimize": True, "subsampling": 0})
    plt.close(fig)


if __name__ == "__main__":
    cover()
    comparisons()
