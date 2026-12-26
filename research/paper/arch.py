# Рисует схему архитектуры Verix (рис. 1 в работе) на русском и казахском → research/fig/[kk/]fig5_arch.png
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

FIG = Path(__file__).resolve().parents[1] / "fig"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
FILES = ["index.html, css/styles.css"]
TEXT = {
    "ru": dict(
        browser=("Браузер ученика (PWA)", FILES + ["app.js — профиль, SkillProof,", "TalentMatch, рейтинги", "edupath.js — роадмап", "game.js — XP, уровни", "enhance.js — офлайн,", "доступность", "", "localStorage: XP, роадмап,", "заявки, копия профиля"]),
        server=("Serverless-функции", ["Vercel", "", "/api/skillproof", "сбор данных GitHub,", "рубрика + JSON-схема", "", "/api/roadmap", "4 фазы обучения", "", "вход, профиль, рейтинг,", "чат, классы", "", "Ключ ИИ — только здесь"]),
        right=[("GitHub API", ["языки, файлы, коммиты,", "README, тесты, CI"]), ("Groq API", ["модель gpt-oss-120b,", "строгий JSON-ответ"]), ("База Upstash Redis", ["аккаунты, навыки,", "рейтинг, чат, классы"])],
        back="балл, вердикт"),
    "kk": dict(
        browser=("Оқушының браузері (PWA)", FILES + ["app.js — профиль, SkillProof,", "TalentMatch, рейтингтер", "edupath.js — жол картасы", "game.js — XP, деңгейлер", "enhance.js — офлайн,", "қолжетімділік", "", "localStorage: XP, жол картасы,", "өтінімдер, профиль көшірмесі"]),
        server=("Serverless-функциялар", ["Vercel", "", "/api/skillproof", "GitHub деректерін жинау,", "рубрика + JSON-схема", "", "/api/roadmap", "оқудың 4 кезеңі", "", "кіру, профиль, рейтинг,", "чат, сыныптар", "", "ЖИ кілті — тек осында"]),
        right=[("GitHub API", ["тілдер, файлдар, коммиттер,", "README, тесттер, CI"]), ("Groq API", ["gpt-oss-120b моделі,", "қатаң JSON-жауап"]), ("Upstash Redis базасы", ["аккаунттар, дағдылар,", "рейтинг, чат, сыныптар"])],
        back="балл, қорытынды"),
}


def draw(lang, out):
    t = TEXT[lang]
    fig, ax = plt.subplots(figsize=(9, 5.2)); ax.set_xlim(0, 100); ax.set_ylim(4, 58); ax.axis("off")

    def box(x, y, w, h, title, lines, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.5", fc=color, ec="#334155", lw=1.2))
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", weight="bold", fontsize=10.5)
        ax.text(x + w / 2, y + h - 6, "\n".join(lines), ha="center", va="top", fontsize=8.6, linespacing=1.45)

    def arrow(x1, x2, y, label="", style="-|>"):
        ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle=style, lw=1.4, color="#334155"))
        if label:
            ax.text((x1 + x2) / 2, y + 1.2, label, ha="center", fontsize=7.4, color="#334155")

    box(1.5, 8, 29, 46, *t["browser"], "#e0e9ff")
    box(43, 8, 24.5, 46, *t["server"], "#dcfce7")
    for y, color, (title, lines) in zip((41, 24.5, 8), ("#fef3c7", "#fde2e7", "#e0f2fe"), t["right"]):
        box(72.5, y, 26, 13, title, lines, color)
        arrow(68.1, 71.9, y + 6.5, style="<|-|>")
    arrow(31.2, 42.3, 36, "POST JSON")
    arrow(42.3, 31.2, 26, t["back"])
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


draw("ru", FIG / "fig5_arch.png")
draw("kk", FIG / "kk" / "fig5_arch.png")
print("ok")
