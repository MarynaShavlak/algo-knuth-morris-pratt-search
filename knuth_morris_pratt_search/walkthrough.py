# -*- coding: utf-8 -*-
"""Покрокова візуалізація «код ↔ дані» для алгоритму KMP — ОКРЕМО для двох фаз.

KMP має дві самостійні функції, тож і панелі «код ↔ дані» дві:

* **Передобробка** (:data:`CODE_LPS`) — ліворуч код ``compute_lps`` із підсвіченими
  активними рядками, праворуч — **таблиця lps**, що будується (символи + значення
  + покажчик ``length``);
* **Пошук** (:data:`CODE_SEARCH`) — ліворуч код ``kmp_search``, праворуч —
  **вирівнювання «текст ↔ шаблон»** із зеленим бордюром звіреного префікса й
  курсорами ``i``/``j``.

Колір рядка коду кодує семантику кроку: 🟡 активний рядок (цикл / перевірка умови),
🟢 «позитивна» гілка (збіг: ``length+=1``/``lps[i]=length`` або ``i+=1, j+=1`` чи
``return i-j``), 🔴 «негативна» гілка (відкіт ``length=lps[length-1]`` / стрибок
``j=lps[j-1]`` / ``lps[i]=0`` / ``return -1``), 🔵 просування індексу.

Три незалежні блоки + композитор (як у бульбашковому розборі):

* **журнал** (:func:`build_lps_steps`, :func:`build_search_steps`) — переганяє
  журнал подій ``core`` у список **незмінних знімків** із мапою підсвічування та
  сирою подією під ключем ``event``; знає алгоритм, нічого не малює;
* **кодова панель** (:func:`draw_code_panel`) — малює код і підсвічує рядки за
  мапою ``{індекс: колір}`` зі знімка; нічого не знає про алгоритм;
* **панель даних** — повторно використовуємо
  :func:`…visualization._draw_lps_grid` (lps) та
  :func:`…visualization.draw_alignment` (пошук);
* **композитор** (:func:`render_code_step`, :func:`draw_code_walkthrough_grid`) —
  складає панелі в одну фігуру / у високу сітку.

Двомовність: увесь видимий текст через :func:`…i18n.t`; кольори — зі ``style``.
Сам код (:data:`CODE_LPS`/:data:`CODE_SEARCH`) — мовно-нейтральний (дослівно з
конспекту).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

from .core import compute_lps_steps, kmp_search_steps
from .i18n import t
from .style import (
    GREEN_TXT,
    HL_ACTIVE,
    HL_MATCH,
    HL_MISS,
    HL_MOVE,
    MISS_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
)
from .visualization import (
    _draw_lps_grid,
    draw_alignment,
    lps_step_caption,
    lps_step_title,
    search_step_caption,
    search_step_title,
)

__all__ = [
    "CODE_LPS",
    "CODE_SEARCH",
    "build_lps_steps",
    "build_search_steps",
    "pick_illustrative",
    "draw_code_panel",
    "render_code_step",
    "draw_code_walkthrough_grid",
    "code_legend_handles",
]

# ---------------------------------------------------------------------------
# «Код як дані»: один елемент списку = один рядок коду. Індекси СТАБІЛЬНІ — саме
# на них посилається мапа підсвічування `hl`. Дослівно повторює базові
# реалізації core.compute_lps / core.kmp_search (як у конспекті).
# ---------------------------------------------------------------------------
CODE_LPS: List[str] = [
    "def compute_lps(pattern):",                  # 0
    "    lps = [0] * len(pattern)",               # 1
    "    length = 0",                             # 2
    "    i = 1",                                   # 3
    "    while i < len(pattern):",                # 4
    "        if pattern[i] == pattern[length]:",  # 5
    "            length += 1",                     # 6
    "            lps[i] = length",                 # 7
    "            i += 1",                          # 8
    "        else:",                               # 9
    "            if length != 0:",                # 10
    "                length = lps[length - 1]",   # 11
    "            else:",                           # 12
    "                lps[i] = 0",                  # 13
    "                i += 1",                      # 14
    "    return lps",                              # 15
]

CODE_SEARCH: List[str] = [
    "def kmp_search(main_string, pattern):",      # 0
    "    M = len(pattern)",                        # 1
    "    N = len(main_string)",                    # 2
    "    lps = compute_lps(pattern)",              # 3
    "    i = j = 0",                               # 4
    "    while i < N:",                            # 5
    "        if pattern[j] == main_string[i]:",   # 6
    "            i += 1",                          # 7
    "            j += 1",                          # 8
    "        elif j != 0:",                        # 9
    "            j = lps[j - 1]",                  # 10
    "        else:",                               # 11
    "            i += 1",                          # 12
    "        if j == M:",                          # 13
    "            return i - j",                    # 14
    "    return -1",                               # 15
]

# Семантичні набори підсвічування (значення — кольори зі style.py).
_HL_LPS = {
    "init":     {1: HL_ACTIVE, 2: HL_ACTIVE, 3: HL_ACTIVE},
    "compare":  {4: HL_ACTIVE, 5: HL_ACTIVE},
    "set":      {5: HL_ACTIVE, 6: HL_MATCH, 7: HL_MATCH, 8: HL_MOVE},
    "fallback": {5: HL_ACTIVE, 9: HL_ACTIVE, 10: HL_ACTIVE, 11: HL_MISS},
    "zero":     {5: HL_ACTIVE, 9: HL_ACTIVE, 12: HL_ACTIVE, 13: HL_MISS, 14: HL_MOVE},
    "final":    {15: HL_MATCH},
}

_HL_SEARCH = {
    "init":         {1: HL_ACTIVE, 2: HL_ACTIVE, 3: HL_ACTIVE, 4: HL_ACTIVE},
    "compare":      {5: HL_ACTIVE, 6: HL_ACTIVE},
    "advance_both": {6: HL_ACTIVE, 7: HL_MATCH, 8: HL_MATCH},
    "shift":        {6: HL_ACTIVE, 9: HL_ACTIVE, 10: HL_MISS},
    "advance_i":    {6: HL_ACTIVE, 11: HL_ACTIVE, 12: HL_MOVE},
    "match_found":  {13: HL_ACTIVE, 14: HL_MATCH},
    "not_found":    {15: HL_MISS},
    "final_found":  {13: HL_ACTIVE, 14: HL_MATCH},
    "final_miss":   {15: HL_MISS},
}


# ---------------------------------------------------------------------------
# Блок 1 — журнал кроків (знімки НЕЗМІННІ; кожен несе сиру подію під "event")
# ---------------------------------------------------------------------------
def build_lps_steps(pattern: str) -> List[Dict]:
    """Журнал знімків «код ↔ таблиця lps» для покрокових панелей побудови ``lps``.

    Кожна подія журналу :func:`…core.compute_lps_steps` (окрім ``advance``)
    розгортається у знімок: мапа підсвічування рядків ``CODE_LPS``, заголовок,
    вердикт і сира подія під ключем ``event`` (щоб картинка й текст ішли з одного
    списку). Кадри ``advance`` пропускаємо — просування ``i`` видно на наступному
    порівнянні.
    """
    _, events = compute_lps_steps(pattern)
    steps: List[Dict] = []
    for e in events:
        kind = e["kind"]
        if kind == "advance":
            continue
        hl = _HL_LPS.get(kind, {})
        steps.append({
            "kind": kind,
            "panel": "lps",
            "event": e,
            "hl": dict(hl),
            "title": lps_step_title(e),
            "caption": lps_step_caption(e),
        })
    return steps


def build_search_steps(main_string: str, pattern: str,
                       *, col_window=None) -> List[Dict]:
    """Журнал знімків «код ↔ вирівнювання» для покрокових панелей пошуку.

    Кожна подія журналу :func:`…core.kmp_search_steps` (окрім допоміжних
    дублікатів) розгортається у знімок із мапою підсвічування рядків
    ``CODE_SEARCH``, заголовком, вердиктом і сирою подією під ключем ``event``.

    :param col_window: ``(lo, hi)`` — для довгого тексту (конспект) показувати у
        панелі лише стовпці ``[lo, hi)`` (індекси лишаються абсолютними).
    """
    _, events = kmp_search_steps(main_string, pattern)
    steps: List[Dict] = []
    for e in events:
        kind = e["kind"]
        if kind == "final":
            hl_key = "final_found" if int(e["result"]) >= 0 else "final_miss"
        else:
            hl_key = kind
        hl = _HL_SEARCH.get(hl_key, {})
        steps.append({
            "kind": kind,
            "panel": "search",
            "event": e,
            "hl": dict(hl),
            "title": search_step_title(e),
            "caption": search_step_caption(e),
            "col_window": col_window,
        })
    return steps


def pick_illustrative(steps: List[Dict]) -> List[Dict]:
    """Зріз журналу для СТАТИЧНОЇ сітки: лише розв'язки, без «інтриги» порівнянь.

    Кадри ``compare`` (питання «а чи збігаються символи?») важливі в анімації, але
    в статичній сітці подвоювали б кожен рядок. Для lps лишаємо
    ``init``/``set``/``fallback``/``zero``/``final``; для пошуку —
    ``init``/``advance_both``/``shift``/``advance_i``/``match_found``/``not_found``.
    Проміжні службові кадри (``compare``, ``final``) у сітку не входять.
    """
    drop = {"compare", "final"}
    return [s for s in steps if s["kind"] not in drop]


# ---------------------------------------------------------------------------
# Блок 2 — кодова панель (ліворуч)
# ---------------------------------------------------------------------------
def draw_code_panel(ax, highlights: Dict[int, str], code: Sequence[str],
                    *, fontsize: float = 10.5) -> None:
    """Малює ``code`` на осі ``ax`` і підсвічує рядки за мапою ``highlights``.

    :param highlights: ``{індекс_рядка: колір_заливки}`` зі знімка журналу.
    Рендер **чистий**: та сама мапа → та сама картинка, без знання про алгоритм.
    """
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nlines = len(code)
    line_h = 1.0 / nlines
    for idx, line in enumerate(code):
        y = 1.0 - (idx + 0.5) * line_h
        if idx in highlights:
            ax.add_patch(Rectangle((0, y - line_h * 0.46), 1, line_h * 0.92,
                                   facecolor=highlights[idx], edgecolor="none", zorder=0))
        ax.text(0.02, y, line, family="monospace", fontsize=fontsize,
                va="center", ha="left", color=TEXT_DARK, zorder=2)


def code_legend_handles() -> List[Patch]:
    """Хендли легенди підсвічування коду (для ``fig.legend``)."""
    return [
        Patch(facecolor=HL_ACTIVE, edgecolor="none", label=t("активний рядок")),
        Patch(facecolor=HL_MATCH, edgecolor="none", label=t("збіг / знайдено")),
        Patch(facecolor=HL_MISS, edgecolor="none", label=t("розбіжність / відкіт")),
        Patch(facecolor=HL_MOVE, edgecolor="none", label=t("просування індексу")),
    ]


def _caption_color(kind: str) -> str:
    """Колір підпису-вердикту за типом кроку."""
    if kind in ("set", "advance_both", "match_found", "final"):
        return GREEN_TXT
    if kind in ("fallback", "zero", "shift", "not_found"):
        return MISS_COLOR
    return TEXT_FORMULA


# ---------------------------------------------------------------------------
# Блок 3 — панель даних (праворуч): lps-таблиця або вирівнювання
# ---------------------------------------------------------------------------
def _draw_data_panel(ax, step: Dict) -> None:
    """Малює праву панель знімка: таблицю ``lps`` або вирівнювання «текст ↔ шаблон»."""
    if step["panel"] == "lps":
        _draw_lps_grid(ax, step["event"], fs=13.0)
    else:
        draw_alignment(ax, step["event"], show_badge=False, show_index=True,
                       value_fs=12.5, col_window=step.get("col_window"))


# ---------------------------------------------------------------------------
# Композитор — одна фігура на крок (анімація) + повна сітка (статика)
# ---------------------------------------------------------------------------
def _code_for(step: Dict) -> List[str]:
    return CODE_LPS if step["panel"] == "lps" else CODE_SEARCH


def render_code_step(
    step: Dict,
    *,
    figsize=(11.5, 4.0),
    code: Optional[Sequence[str]] = None,
):
    """Один крок → одна фігура ``[код | дані]`` (кадр для анімації).

    :returns: об'єкт ``Figure``.
    """
    if code is None:
        code = _code_for(step)
    fig, (axc, axd) = plt.subplots(
        1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.15, 1.25]})
    draw_code_panel(axc, step["hl"], code)
    _draw_data_panel(axd, step)
    axd.set_title(step["title"], fontsize=11.5)
    if step.get("caption"):
        fig.text(0.5, 0.03, step["caption"], ha="center", va="bottom",
                 fontsize=10.5, color=_caption_color(step["kind"]))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.14, wspace=0.06)
    return fig


def draw_code_walkthrough_grid(
    steps: List[Dict],
    suptitle: str,
    *,
    code: Optional[Sequence[str]] = None,
    row_h: float = 3.4,
    width: float = 11.5,
    legend: bool = True,
):
    """Усі ``steps`` в ОДНІЙ високій сітці: рядок = ``[код | дані]``.

    :param steps: журнал (повний або зріз :func:`pick_illustrative`).
    :returns: об'єкт ``Figure``.
    """
    nrow = len(steps)
    fig, axes = plt.subplots(nrow, 2, figsize=(width, row_h * nrow),
                             gridspec_kw={"width_ratios": [1.15, 1.25]})
    if nrow == 1:
        axes = [axes]
    for r, step in enumerate(steps):
        axc, axd = axes[r]
        draw_code_panel(axc, step["hl"], code if code is not None else _code_for(step))
        _draw_data_panel(axd, step)
        axd.set_title(step["title"], fontsize=10.5)
        if step.get("caption"):
            axd.text(0.5, -0.18, step["caption"], transform=axd.transAxes,
                     ha="center", va="top", fontsize=9.5,
                     color=_caption_color(step["kind"]), clip_on=False)

    fig.suptitle(suptitle, fontsize=14, fontweight="bold")
    if legend:
        fig.legend(handles=code_legend_handles(), loc="lower center", ncol=4,
                   frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.004))
    bottom = 0.03 if legend else 0.01
    fig.tight_layout(rect=(0, bottom, 1, 0.985), h_pad=3.6)
    return fig
