# Blaze fonts

<picture><source media="(prefers-color-scheme: dark)" srcset="specimen-dark.png"><img alt="Blaze Sans, Blaze Serif and Blaze Mono in five weights, with text, mathematics and code" src="specimen-light.png"></picture>

The fonts of [Blaze](https://github.com/indexable-inc/blaze): three families that belong together, in five weights each: Light, Regular, Medium, SemiBold and Bold. Capitals and small letters have the same heights in all of them, so they mix in one line.

- **Blaze Sans** is for interfaces and titles.
- **Blaze Serif** is for long text. It has the skeleton of Sans, thin level strokes and short, sharp serifs.
- **Blaze Mono** is for code. Every weight has the same width, so Bold never moves a line. `->`, `=>`, `!=`, `<=`, `::`, `..=` and nine more are drawn as one sign, and still take their own columns.

Sans and Serif have Latin letters with accents, Greek, arrows and more than 120 mathematical signs. They also set mathematics by themselves, in every weight.

## Use them

Install the files `fonts/*.ttf`. For the web:

```css
@font-face { font-family: "Blaze Sans"; font-weight: 400; src: url(BlazeSans-Regular.woff2) }
@font-face { font-family: "Blaze Sans"; font-weight: 700; src: url(BlazeSans-Bold.woff2) }
```

Write the name in full: `Serif` alone means any font with serifs. A woff2 file of Sans or Serif is below 60 KB, one of Mono below 20 KB.

| OpenType feature | Families | What it does |
|---|---|---|
| `tnum` | Sans, Serif | Figures of one width, for tables. In CSS: `font-variant-numeric: tabular-nums` |
| `zero` | all | A zero with a stroke |
| `sups`, `subs` | Sans, Serif | Small raised and lowered figures |
| `kern` | Sans, Serif | Pairs such as `AV` and `To` stand closer. On by default |
| `calt` | Mono | `m` changes beside `i` and `l`. On by default |

## Mathematics

Sans and Serif have an OpenType `MATH` table: brackets, bars, roots, braces and arrows grow with what they hold, and sums and integrals have a larger form. A browser needs only the font:

```html
<style>math { font-family: "Blaze Serif" }</style>
<math display="block"><munderover><mo>∑</mo><mrow><mi>k</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><mi>k</mi></math>
```

LuaLaTeX and XeLaTeX should take them through `unicode-math` with `\setmathfont{BlazeSerif-Regular.ttf}`; that is not tested yet. The italic letters are there for mathematics only (U+1D434 and what follows). There are also upright bold letters and ℝ ℕ ℤ ℚ ℂ, but no script and no Fraktur letters.

## Change them

There are no drawings, only programs. For Sans and Serif a letter is a centre line, and an elliptical pen gives it its thickness: wide in upright strokes, thin in level ones. The spaces between letters and the kerning are measured from the shapes.

| File | What is in it |
|---|---|
| [`styles.py`](styles.py) | The numbers that make a family and a weight. Start here |
| [`pen.py`](pen.py) | The pen, and the way from its ink to smooth curves |
| [`letters.py`](letters.py), [`greek.py`](greek.py), [`signs.py`](signs.py), [`accents.py`](accents.py) | The drawings, which Sans and Serif share |
| [`maths.py`](maths.py) | Italic letters, growing brackets and the `MATH` table |
| [`spacing.py`](spacing.py), [`family.py`](family.py) | Spaces and kerning, and the finished font |
| [`mono.py`](mono.py) | Mono, all of it |

```
uv run --with-requirements requirements.txt python build.py              # all fonts, about 20 seconds
uv run --with-requirements requirements.txt python build.py Serif-Bold   # one of them
uv run --with-requirements requirements.txt python test.py
```

The tests check for each weight that all characters are there, that the heights match, that no hole closes, that curves are smooth, that no two letters come too close and that the `MATH` table is complete. Then Chrome has to stretch a bracket and to place the limits of a sum. `specimen.html` is the page in the picture.

There is no italic for text yet.

## Licence

Not chosen yet. Until there is one, all rights are reserved.
