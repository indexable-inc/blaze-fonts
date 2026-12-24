# Blaze Mono

<picture><source media="(prefers-color-scheme: dark)" srcset="specimen-dark.png"><img alt="Blaze Mono in five weights, its joined signs, all letters, and some code" src="specimen-light.png"></picture>

The monospace font of [Blaze](https://github.com/indexable-inc/blaze). Five weights, made for reading code: Light, Regular, Medium, SemiBold and Bold.

- **Every weight has the same width and the same heights.** Bold never moves a line.
- **`->`, `=>`, `!=`, `<=`, `::`, `..=` and nine more are drawn as one sign**, and still take their own columns.
- **`m` changes beside `i` and `l`**, so that a word like *programming* is evenly grey.
- **The zero has a dot.** The OpenType feature `zero` gives it a stroke instead.
- Letters with accents, box drawing, blocks and the arrows of a terminal prompt are included.

## Use it

Install the files `fonts/*.ttf` and choose *Blaze Mono* in your editor. For the web:

```css
@font-face { font-family: "Blaze Mono"; font-weight: 400; src: url(BlazeMono-Regular.woff2) }
@font-face { font-family: "Blaze Mono"; font-weight: 700; src: url(BlazeMono-Bold.woff2) }
```

## Change it

There are no drawings, only [`build.py`](build.py). A letter is a line, such as `M52 509L241 36H278L468 509` for the v, and the program gives it its thickness. For another weight the outline grows, then goes back to its height and into its width.

```
uv run --with-requirements requirements.txt python build.py
uv run --with-requirements requirements.txt python test.py
```

The tests check for each weight that all characters are there and equally wide, that the signs join, that the heights match, that no hole closes and that no two letters come too close.

There is no italic yet.

## Licence

Not chosen yet. Until there is one, all rights are reserved.
