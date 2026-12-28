# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| tools/latin.py | Original bitmap designs drawn for this project | MIT, same as repo | yes | English game text | 5×7 ink plus descenders, 6px advance, 4-bit alpha |
| fonts/LiberationSans-Regular.ttf | Liberation Fonts 2 | OFL 1.1 (`LICENSE-Liberation.txt`) | yes | movie captions (`tools/movie.py`) | none |
| fonts/LiberationSans-Bold.ttf | Liberation Fonts 2 | OFL 1.1 (`LICENSE-Liberation.txt`) | yes | title menu (`tools/gfx.py`) | none |
| fonts/LilitaOne-Regular.ttf | Google Fonts, Lilita One | OFL 1.1 (`OFL-lilitaone.txt`) | yes | level up/down and trap banners (`tools/gfx.py`) | none |

The 3x5 letters of the status tags are drawn in `tools/gfx.py`.

The original PGF stays on the player's disc. The name entry grid and characters in player-entered names still use it.
