#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""汐風ラリー 完全版キャラクター拡張ロードマップを描く。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

BG = "#0B1020"
INK = "#F4F6FF"
SOFT = "#AEB8D4"
MUTED = "#6E7A99"
GRID = "#26304D"

PHASES = [
    ("F0", "共通UI基盤", 0.0, 0.7, "#5B7FD6", "24人データ / セーブ移行 / テスト"),
    ("第1波", "澪・めぐみ・琴子・ほのか", 0.7, 2.2, "#E86A92", "8人 / 16系統"),
    ("第2波", "つむぎ・莉緒・ひより・千歌音", 2.2, 3.7, "#F2A65A", "12人 / 24系統"),
    ("第3波", "すず・こはる・ひなた・なぎさ", 3.7, 5.2, "#6CC5B0", "16人 / 32系統"),
    ("第4波", "九葉・まひる・伊織・芽依", 5.2, 6.7, "#9B8BE0", "20人 / 40系統"),
    ("第5波", "柚羽・奈穂・碧・蓮花", 6.7, 8.2, "#E05C6E", "24人 / 48系統"),
    ("最終QA", "全ルート・UI・負荷", 8.2, 9.2, "#8FA0BD", "97エンド / 30人物"),
]

fig = plt.figure(figsize=(16, 9), facecolor=BG)
gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1.2], hspace=0.18,
                      left=0.035, right=0.975, top=0.855, bottom=0.09)

# ---------------- header ----------------
fig.text(0.045, 0.95, "汐風ラリー  キャラクター完全版ロードマップ", color=INK,
         fontsize=27, fontweight="bold", va="top")
fig.text(0.045, 0.902, "30人物 / 24対象 / 48系統 / 53関係  —  現在4人から、5波に分けて完成させる",
         color=SOFT, fontsize=13.5, va="top")

pill = FancyBboxPatch((0.675, 0.892), 0.295, 0.055, boxstyle="round,pad=0.012,rounding_size=0.02",
                      transform=fig.transFigure, facecolor="#1B2440", edgecolor="#3A4668", linewidth=1.2)
fig.patches.append(pill)
fig.text(0.8225, 0.919, "概算 2,000〜3,000 クレジット  /  7〜10週間", color=INK,
         fontsize=12.5, ha="center", va="center", fontweight="bold")

# ---------------- gantt ----------------
ax = fig.add_subplot(gs[0])
ax.set_facecolor(BG)
ax.set_xlim(-3.55, 9.35)
ax.set_ylim(-0.7, len(PHASES) - 0.25)
ax.invert_yaxis()
ax.grid(axis="x", color=GRID, linewidth=0.8, alpha=0.75)
ax.set_axisbelow(True)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.tick_params(axis="x", colors=SOFT, labelsize=10.5, length=0, pad=8)
ax.tick_params(axis="y", length=0, pad=0)
ax.set_xticks([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
ax.set_xticklabels(["開始", "1週", "2週", "3週", "4週", "5週", "6週", "7週", "8週", "9週"])
ax.set_yticks([])

# vertical divider between labels and timeline
ax.axvline(-0.08, color=GRID, linewidth=1.1, alpha=0.9, zorder=1)

for i, (tag, name, start, end, color, note) in enumerate(PHASES):
    y = i
    if i % 2 == 0:
        ax.add_patch(Rectangle((-3.55, y - 0.42), 12.9, 0.84, facecolor="#0F162A",
                               edgecolor="none", zorder=0))
    # left labels
    ax.text(-3.45, y - 0.13, tag, color=color, fontsize=12.5, fontweight="bold",
            va="center", ha="left", zorder=5)
    ax.text(-3.45, y + 0.20, name, color=INK, fontsize=10.8,
            va="center", ha="left", zorder=5)
    # bar
    bar = FancyBboxPatch((start + 0.02, y - 0.23), max(end - start - 0.04, 0.18), 0.46,
                         boxstyle="round,pad=0.0,rounding_size=0.08",
                         facecolor=color, edgecolor="none", alpha=0.96, zorder=3)
    ax.add_patch(bar)
    # inside bar: people count
    if end - start >= 0.65 and tag != "最終QA":
        label = "基盤" if tag == "F0" else f"{4}人"
        ax.text((start + end) / 2, y, label, color="#0B1020", fontsize=10.5,
                fontweight="bold", va="center", ha="center", zorder=6)
    # right note
    if tag == "最終QA":
        ax.text(9.28, y - 0.33, note, color=SOFT, fontsize=9.8, va="center", ha="right", zorder=6)
    else:
        ax.text(9.28, y, note, color=SOFT, fontsize=9.8, va="center", ha="right", zorder=6)

for x in [0.7, 2.2, 3.7, 5.2, 6.7, 8.2]:
    ax.axvline(x, color=GRID, linewidth=0.8, linestyle=(0, (2, 3)), alpha=0.65, zorder=1)

# ---------------- cumulative ----------------
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor(BG)
ax2.set_xlim(-3.55, 9.35)
ax2.set_ylim(0, 27)
ax2.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.6)
ax2.set_axisbelow(True)
for spine in ax2.spines.values():
    spine.set_visible(False)
ax2.tick_params(axis="both", colors=SOFT, labelsize=10, length=0, pad=6)
ax2.set_yticks([4, 8, 12, 16, 20, 24])
ax2.set_xticks([0, 0.7, 2.2, 3.7, 5.2, 6.7, 8.2, 9.2])
ax2.set_xticklabels(["現在", "F0", "第1波", "第2波", "第3波", "第4波", "第5波", "QA"])

steps_x = [0, 0.7, 0.7, 2.2, 2.2, 3.7, 3.7, 5.2, 5.2, 6.7, 6.7, 8.2, 8.2, 9.2]
steps_y = [4, 4, 4, 8, 8, 12, 12, 16, 16, 20, 20, 24, 24, 24]
ax2.plot(steps_x, steps_y, color="#E86A92", linewidth=3.0, solid_joinstyle="round", zorder=4)
ax2.fill_between(steps_x, steps_y, step="post", color="#E86A92", alpha=0.09, zorder=2)
for x, y, label in [(2.2, 8, "8人"), (3.7, 12, "12人"), (5.2, 16, "16人"), (6.7, 20, "20人"), (8.2, 24, "24人")]:
    ax2.scatter([x], [y], s=48, color="#F4F6FF", edgecolor="#E86A92", linewidth=1.8, zorder=6)
    ax2.annotate(label, (x, y), textcoords="offset points", xytext=(0, 9), ha="center",
                 color=INK, fontsize=10.5, fontweight="bold", zorder=7)

# bottom-left summary inside cumulative panel
ax2.text(-3.45, 23.2, "現在 4人", color=SOFT, fontsize=10, ha="left", va="center")
ax2.text(-3.45, 19.0, "→ 完全版 24人", color=INK, fontsize=13, fontweight="bold", ha="left", va="center")
ax2.text(-3.45, 14.2, "48系統 / 682イベント", color=SOFT, fontsize=9.5, ha="left", va="center")
ax2.text(-3.45, 10.2, "各波で品質ゲート", color=MUTED, fontsize=9.5, ha="left", va="center")

fig.text(0.045, 0.025, "各波は単独でプレビュー可能な完成単位。第1波までで8人・16系統。公開は明示指示があるまで行わない。",
         color=MUTED, fontsize=10, va="bottom")

out = "/home/ubuntu/output/shiorally_full_cast_roadmap.png"
fig.savefig(out, dpi=160, facecolor=BG, bbox_inches="tight", pad_inches=0.22)
print(out)
