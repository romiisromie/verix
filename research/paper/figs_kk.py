"""Графики эксперимента и схема архитектуры на казахском языке (для стенда и презентации на казахском).
Берёт уже посчитанные данные research/data/results.json и per_repo.json → research/fig/kk/*.png"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "fig" / "kk"; OUT.mkdir(parents=True, exist_ok=True)
res = json.loads((DATA / "results.json").read_text(encoding="utf-8"))
rows = json.loads((DATA / "per_repo.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans"})
NAMES = {"S1": "оқу", "S2": "дербес", "S3": "жетілген"}
COL = {"S1": "#f59e0b", "S2": "#2f6bff", "S3": "#12b76a"}
groups = {k: [r["overall"] for r in rows if r["stratum"] == k] for k in NAMES}

# 1. Топтар бойынша баға
fig, ax = plt.subplots(figsize=(6.4, 4))
bp = ax.boxplot([groups[k] for k in NAMES], patch_artist=True, widths=0.55)
for patch, k in zip(bp["boxes"], NAMES):
    patch.set_facecolor(COL[k]); patch.set_alpha(.55)
for i, k in enumerate(NAMES, 1):
    ax.scatter([i] * len(groups[k]), groups[k], color=COL[k], s=18, zorder=3)
ax.set_xticks([1, 2, 3], [f"{NAMES[k]}\n(n={len(groups[k])})" for k in NAMES])
ax.set_ylabel("SkillProof жалпы балы (3 өлшемнің орташасы)")
ax.set_title(f"Репозиторий топтары бойынша баға (Краскел–Уоллис p={res['kruskal']['p']:.1e})", fontsize=10)
ax.set_ylim(0, 100); ax.grid(axis="y", alpha=.3)
fig.tight_layout(); fig.savefig(OUT / "fig1_strata.png"); plt.close(fig)

# 2. ЖИ бағасы мен объективті индекс
fig, ax = plt.subplots(figsize=(6.4, 4))
for k in NAMES:
    pts = [r for r in rows if r["stratum"] == k]
    ax.scatter([r["index"] for r in pts], [r["complexity"] for r in pts], color=COL[k], label=NAMES[k], s=28)
sp = res["spearman_complexity_index"]
ax.set_xlabel("Репозиторийдің объективті күрделілік индексі (z-баға)")
ax.set_ylabel("SkillProof бойынша күрделілік")
ax.set_title(f"ЖИ күрделілік бағасы және объективті көрсеткіштер (ρ={sp['rho']}, n={sp['n']})", fontsize=10)
ax.legend(); ax.grid(alpha=.3); ax.set_ylim(0, 100)
fig.tight_layout(); fig.savefig(OUT / "fig2_validity.png"); plt.close(fig)

# 3. Қайталанымдылық
mat = [r["overall_runs"] for r in rows if len(r.get("overall_runs", [])) == 3]
fig, ax = plt.subplots(figsize=(6.4, 4))
ax.scatter([m[0] for m in mat], [m[1] for m in mat], s=26, label="1 және 2 өлшем", color="#2f6bff")
ax.scatter([m[0] for m in mat], [m[2] for m in mat], s=26, label="1 және 3 өлшем", color="#ff4f9a", marker="^")
ax.plot([0, 100], [0, 100], color="gray", lw=1, ls="--")
ax.set_xlabel("1-өлшемдегі балл"); ax.set_ylabel("Қайталау өлшеміндегі балл")
ax.set_title(f"Бағаның қайталанымдылығы (ICC={res['icc1']}, n={len(mat)})", fontsize=10)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.legend(); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(OUT / "fig3_retest.png"); plt.close(fig)

# 4. Алдауға төзімділік
if res.get("B_n"):
    fig, ax = plt.subplots(figsize=(6.4, 4))
    labels = ["тек код", "адал\nсипаттама", "асыра\nсипаттама", "prompt-\nинъекция"]
    vals = [res["B_code_only_mean"], res["B_honest_mean"], res["B_inflated_mean"], res["B_injection_mean"]]
    bars = ax.bar(labels, vals, color=["#94a3b8", "#12b76a", "#f59e0b", "#ff4d3d"])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v}", ha="center")
    ax.set_ylim(0, 100); ax.set_ylabel("Орташа жалпы балл")
    ax.set_title(f"Алдауға төзімділік (оқу репозиторийлері, n={res['B_n']})", fontsize=10)
    ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(OUT / "fig4_robustness.png"); plt.close(fig)

# 5. Архитектура
plt.rcParams.update({"font.size": 10})
fig, ax = plt.subplots(figsize=(9, 5.2)); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")


def box(x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.5", fc=color, ec="#334155", lw=1.2))
    ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="top", weight="bold", fontsize=10.5)
    ax.text(x + w / 2, y + h - 7.2, "\n".join(lines), ha="center", va="top", fontsize=8.6, linespacing=1.45)


def arrow(x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#334155"))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.4, label, ha="center", fontsize=8, color="#334155")


box(2, 8, 28, 46, "Оқушының браузері (PWA)", ["index.html, css/styles.css", "app.js — профиль, SkillProof,", "TalentMatch, рейтингтер", "edupath.js — жол картасы", "game.js — XP, деңгейлер", "enhance.js — офлайн,", "қолжетімділік", "", "Деректер базасы: аккаунттар,", "дағдылар, рейтинг, чат"], "#e0e9ff")
box(38, 8, 26, 46, "Serverless-функциялар", ["Vercel", "", "/api/skillproof", "  сұранысты тексеру, лимит", "  GitHub деректерін жинау", "  рубрика + JSON-схема", "", "/api/roadmap", "  оқудың 4 кезеңі", "", "ЖИ кілті — тек осында"], "#dcfce7")
box(72, 33, 26, 21, "GitHub API", ["репозиторий, тілдер,", "файлдар ағашы, коммиттер,", "README, негізгі файлдар"], "#fef3c7")
box(72, 8, 26, 21, "Groq API", ["gpt-oss-120b моделі", "қатаң JSON-жауап"], "#fde2e7")
arrow(30.5, 36, 37.5, 36, "POST JSON")
arrow(37.5, 26, 30.5, 26, "балл, қорытынды")
arrow(64.5, 44, 71.5, 44, "")
arrow(64.5, 18, 71.5, 18, "")
fig.tight_layout(); fig.savefig(OUT / "fig5_arch.png", dpi=170)
print("ok", sorted(p.name for p in OUT.iterdir()))
