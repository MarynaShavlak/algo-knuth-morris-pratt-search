# Швидкий старт

**🇺🇦 Українська**  ·  [🇬🇧 English](USAGE.en.md)

> Частина документації проєкту [«Алгоритм Кнута-Морріса-Пратта (KMP): покроковий розбір»](README.md). Тут — команди встановлення, запуску прикладів і тестів. Структуру репозиторію див. у [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

> **Потрібен Python ≥ 3.8.** Код використовує `from __future__ import annotations`, тож працює на 3.8+ (розробляється й тестується на 3.12).

```bash
# 1. Залежності
pip install -r requirements.txt
# або встановити пакет у режимі розробки:
pip install -e .
# (опційно) MP4-відео анімацій без root — додає ffmpeg із пакета imageio-ffmpeg:
pip install -e ".[video]"

# 2. Відтворити всі рисунки й текстові виводи (українською → docs/images/)
python examples/00_intuition.py          # інтуїція: ідея lps + один стрибок пошуку
python examples/01_lps.py                # ФАЗА 1: префіксна функція (таблиці lps, крок відкоту)
python examples/02_search.py             # ФАЗА 2: конспект-приклад пошуку «алг» → 4
python examples/03_vs_naive.py           # KMP проти наївного: лічильники, монотонність i, графік
python examples/04_animations.py         # анімації GIF+MP4: побудова lps + пошук у русі
python examples/05_code_walkthrough.py   # панелі «код ↔ дані» окремо для обох фаз
python examples/06_full_walkthrough.py   # повне трасування конспекту (13 кадрів) + авто-блок у README

# 3. Те саме англійською (→ docs/images/en/) — додайте аргумент `en`:
python examples/01_lps.py en
python examples/04_animations.py en
```

Сім скриптів разом генерують **34 статичні рисунки** (`.png`, зокрема 13 кадрів повного трасування в `docs/images/walkthrough/`), **6 GIF-анімацій** (`.gif`) і **6 MP4-відео** (`.mp4`) у [`docs/images/`](docs/images) та друкують текстові виводи в консоль; з аргументом `en` ті самі медіа англійською потрапляють у [`docs/images/en/`](docs/images/en). Приклад `06_full_walkthrough.py` додатково оновлює блок повного трасування в README між маркерами `<!-- WALKTHROUGH:START/END -->` (ідемпотентно). Виконуються за кілька секунд (анімації — до пів хвилини). **MP4** кодуються лише за наявності `ffmpeg` (системного або з `imageio-ffmpeg`); без нього збираються самі GIF — збірка не падає.

Перевірити коректність алгоритму (результати звірено з вбудованим `str.find()`):

```bash
python tests/test_core.py     # коректність ядра (без зовнішніх залежностей)
python tests/test_smoke.py    # smoke: рендер, GIF та i18n не падають (matplotlib, pillow)
# або обидва через pytest (pip install -e ".[dev]"):
pytest
```

Тести `test_core.py` покривають збіг таблиці `lps` з еталонами конспекту та з **незалежною** брутфорс-перевіркою «префікс = суфікс»; збіг `kmp_search` із вбудованим `str.find()` (усі кейси + серія випадкових входів); відтворення конспекту (`kmp_search(raw, "алг") == 4`); `kmp_search_all` (усі входження, зокрема перекривні); **монотонність `i`** (журнал ніколи не зменшує індекс тексту); **лінійність** (`≤ 2·(n+m)` порівнянь, а на патологічному вході KMP істотно випереджає наївний) і крайові випадки (порожній шаблон → `IndexError`/безпечна обробка, шаблон довший за текст → `-1`, шаблон == текст → `0`, один символ). Smoke-тести `test_smoke.py` перевіряють, що всі функції малювання обох фаз і збірка GIF виконуються без помилок, інваріант повного трасування, а **всі кириличні підписи мають англійський переклад** (аудит `missing_translations`).

Мінімальне використання як бібліотеки:

```python
from knuth_morris_pratt_search import compute_lps, kmp_search, kmp_search_all

print(compute_lps("ABAB"))                             # [0, 0, 1, 2]
print(compute_lps("AABAA"))                            # [0, 1, 0, 1, 2]
print(kmp_search("ABABDABACDABABCABAB", "ABABCABAB"))  # 10
print(kmp_search_all("ABABAB", "AB"))                  # [0, 2, 4]
```
