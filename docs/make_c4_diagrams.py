"""Генерация C4-диаграмм (Context / Container / Component) для финального проекта
warehouse-inventory: API Gateway + Inventory Service + Reports Service + PostgreSQL."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Ellipse, Rectangle

PERSON_FC, PERSON_EC = "#08427B", "#062F57"
SYSTEM_FC, SYSTEM_EC = "#1168BD", "#0B4884"
CONT_FC, CONT_EC = "#438DD5", "#2E6295"
COMP_FC, COMP_EC = "#85BBF0", "#5D8FC4"
TXT_SUB = "#EAF1F8"


def box(ax, cx, cy, w, h, title, tech, desc, fc, ec):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.15",
                                linewidth=1.6, edgecolor=ec, facecolor=fc, zorder=2))
    if tech and desc:
        ax.text(cx, cy + 0.30 * h, title, ha="center", va="center", fontsize=11,
                fontweight="bold", color="white", zorder=3)
        ax.text(cx, cy + 0.02 * h, tech, ha="center", va="center", fontsize=8.5,
                style="italic", color=TXT_SUB, zorder=3)
        ax.text(cx, cy - 0.27 * h, desc, ha="center", va="center", fontsize=8,
                color=TXT_SUB, zorder=3)
    elif tech:
        ax.text(cx, cy + 0.18 * h, title, ha="center", va="center", fontsize=11,
                fontweight="bold", color="white", zorder=3)
        ax.text(cx, cy - 0.22 * h, tech, ha="center", va="center", fontsize=8.5,
                style="italic", color=TXT_SUB, zorder=3)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=11,
                fontweight="bold", color="white", zorder=3)


def cylinder(ax, cx, cy, w, h, title, tech, desc, fc, ec):
    er = w * 0.14
    ax.add_patch(Ellipse((cx, cy - h / 2), w, 2 * er, facecolor=fc, edgecolor="none", zorder=2))
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=fc, edgecolor="none", zorder=2))
    ax.add_patch(Ellipse((cx, cy + h / 2), w, 2 * er, facecolor=fc, edgecolor=ec, lw=1.6, zorder=3))
    ax.plot([cx - w / 2, cx - w / 2], [cy - h / 2, cy + h / 2], color=ec, lw=1.6, zorder=3)
    ax.plot([cx + w / 2, cx + w / 2], [cy - h / 2, cy + h / 2], color=ec, lw=1.6, zorder=3)
    ax.text(cx, cy + 0.24 * h, title, ha="center", va="center", fontsize=11,
            fontweight="bold", color="white", zorder=4)
    ax.text(cx, cy - 0.04 * h, tech, ha="center", va="center", fontsize=8.5,
            style="italic", color=TXT_SUB, zorder=4)
    ax.text(cx, cy - 0.30 * h, desc, ha="center", va="center", fontsize=8, color=TXT_SUB, zorder=4)


def person(ax, cx, cy, name, desc):
    ax.add_patch(FancyBboxPatch((cx - 0.42, cy - 0.75), 0.84, 1.15,
                                boxstyle="round,pad=0,rounding_size=0.3",
                                facecolor=PERSON_FC, edgecolor=PERSON_EC, lw=1.6, zorder=2))
    ax.add_patch(Circle((cx, cy + 0.62), 0.27, facecolor=PERSON_FC, edgecolor=PERSON_EC, lw=1.6, zorder=2))
    ax.text(cx, cy - 1.10, name, ha="center", va="center", fontsize=10.5,
            fontweight="bold", color="#222222", zorder=3)
    ax.text(cx, cy - 1.42, desc, ha="center", va="center", fontsize=8, color="#555555", zorder=3)


def arrow(ax, p1, p2, label="", lx=0.0, ly=0.0, rad=0.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=17, lw=1.7,
                                 color="#555555", connectionstyle=f"arc3,rad={rad}", zorder=1))
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly
        ax.text(mx, my, label, fontsize=8, color="#333333", ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#BBBBBB", lw=0.6, alpha=0.95))


def new_fig(w, h, xlim, ylim, title):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text((xlim[0] + xlim[1]) / 2, ylim[1] - 0.35, title, ha="center", va="center",
            fontsize=15, fontweight="bold", color="#222222")
    return fig, ax


figs = []

# ---------------- C4 Level 1 — Context ----------------
fig, ax = new_fig(13, 8, (0, 13), (0, 8), "C4 Level 1 — Context: система учёта складских товаров")
person(ax, 2.4, 5.6, "Кладовщик", "работает с товарами")
person(ax, 2.4, 2.2, "Менеджер склада", "смотрит отчёты")
box(ax, 8.0, 4.0, 4.6, 2.3, "Система учёта\nскладских товаров", "[Software System]",
    "микросервисная система:\nприход/расход товаров, остатки,\nотчёт по низким остаткам", SYSTEM_FC, SYSTEM_EC)
arrow(ax, (2.95, 5.45), (5.75, 4.75), "добавляет / удаляет товары,\nменяет остатки", lx=-0.35, ly=0.75, rad=-0.1)
arrow(ax, (2.95, 2.45), (5.75, 3.30), "запрашивает отчёт\nпо низким остаткам", lx=-0.4, ly=-0.7, rad=0.1)
figs.append((fig, "c4-level1-context.png"))

# ---------------- C4 Level 2 — Container ----------------
fig, ax = new_fig(15, 9.5, (0, 15), (0, 9.5), "C4 Level 2 — Container: система учёта складских товаров")
person(ax, 2.0, 7.5, "Пользователи", "кладовщик, менеджер склада")
box(ax, 2.0, 4.9, 2.6, 1.4, "Клиент", "[curl / Postman]", "HTTP-запросы к API", CONT_FC, CONT_EC)
box(ax, 5.9, 4.9, 3.0, 1.4, "API Gateway", "[ASP.NET Core, YARP]", "единая точка входа,\nмаршрутизация", CONT_FC, CONT_EC)
box(ax, 10.1, 4.9, 3.3, 1.5, "Inventory Service", "[ASP.NET Core, EF Core]", "CRUD товаров,\nучёт остатков", CONT_FC, CONT_EC)
box(ax, 10.1, 7.6, 3.3, 1.4, "Reports Service", "[ASP.NET Core]", "отчёт по товарам\nс низким остатком", CONT_FC, CONT_EC)
cylinder(ax, 10.1, 1.8, 2.9, 1.5, "PostgreSQL", "[postgres:16]", "товары и остатки,\nvolume db_data", CONT_FC, CONT_EC)
arrow(ax, (2.0, 6.6), (2.0, 5.62), "использует", lx=1.15, ly=-0.28)
arrow(ax, (3.3, 4.9), (4.4, 4.9), "HTTP / JSON", ly=0.42)
arrow(ax, (7.4, 4.9), (8.45, 4.9), "маршрут\n/api/items", ly=0.55)
arrow(ax, (7.2, 5.5), (8.6, 7.0), "маршрут\n/api/reports", lx=-0.75, ly=0.15, rad=-0.15)
arrow(ax, (10.1, 4.15), (10.1, 2.62), "SQL (EF Core)", lx=1.5)
arrow(ax, (10.1, 6.9), (10.1, 5.65), "HTTP GET /api/items", lx=1.85)
figs.append((fig, "c4-level2-container.png"))

# ---------------- C4 Level 3 — Component ----------------
fig, ax = new_fig(15, 9, (0, 15), (0, 9), "C4 Level 3 — Component: внутри Inventory Service")
box(ax, 2.9, 7.5, 3.2, 1.1, "API Gateway", "[YARP]", "", CONT_FC, CONT_EC)
box(ax, 9.6, 7.5, 3.2, 1.1, "Reports Service", "[ASP.NET Core]", "", CONT_FC, CONT_EC)
ax.add_patch(Rectangle((0.5, 1.2), 9.2, 5.5, fill=False, edgecolor="#888888",
                       lw=1.4, linestyle="--", zorder=1))
ax.text(0.75, 1.5, "Inventory Service   [ASP.NET Core]", fontsize=10, fontweight="bold",
        color="#444444", ha="left", va="center")
box(ax, 2.9, 5.1, 3.6, 1.3, "Items Endpoints", "[Minimal API]",
    "GET/POST/PUT/DELETE\n/api/items", COMP_FC, COMP_EC)
box(ax, 7.4, 5.1, 3.2, 1.3, "Db Initializer", "[startup]",
    "EnsureCreated +\nначальные данные", COMP_FC, COMP_EC)
box(ax, 4.9, 3.0, 3.6, 1.4, "InventoryDb", "[EF Core DbContext]",
    "таблица Items", COMP_FC, COMP_EC)
cylinder(ax, 11.8, 3.0, 2.7, 1.5, "PostgreSQL", "[postgres:16]", "товары и остатки", CONT_FC, CONT_EC)
arrow(ax, (2.9, 6.95), (2.9, 5.77), "маршрут /api/items", lx=-1.95)
arrow(ax, (8.5, 6.95), (4.75, 5.6), "HTTP GET /api/items", lx=0.4, ly=0.5, rad=0.12)
arrow(ax, (3.5, 4.45), (4.3, 3.72), "CRUD-операции", lx=-1.35, rad=0.08)
arrow(ax, (6.9, 4.45), (5.6, 3.72), "создаёт схему,\nпишет seed", lx=1.45, rad=-0.08)
arrow(ax, (6.7, 3.0), (10.45, 3.0), "SQL", ly=0.35)
figs.append((fig, "c4-level3-component.png"))

with PdfPages("architecture.pdf") as pdf:
    for fig, png in figs:
        fig.savefig(png, dpi=150, bbox_inches="tight", facecolor="white")
        pdf.savefig(fig, bbox_inches="tight", facecolor="white")
        plt.close(fig)

print("OK: 3 PNG + architecture.pdf")
