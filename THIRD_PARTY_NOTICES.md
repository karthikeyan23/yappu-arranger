# Third-party notices

Yaappu Alavi is licensed under the [Apache License 2.0](LICENSE). It uses the open-source components below. Each one stays under its own licence.

## Python runtime dependencies

These are installed from PyPI by `pip install .`. None of them is copied into this repository.

| Package | Licence | Project |
|---|---|---|
| FastAPI | MIT | https://github.com/fastapi/fastapi |
| Starlette | BSD-3-Clause | https://github.com/Kludex/starlette |
| Pydantic, pydantic-core | MIT | https://github.com/pydantic/pydantic |
| Uvicorn (`uvicorn[standard]`) | BSD-3-Clause | https://uvicorn.dev |
| uvloop | MIT or Apache-2.0 | https://github.com/MagicStack/uvloop |
| httptools | MIT | https://github.com/MagicStack/httptools |
| websockets | BSD-3-Clause | https://github.com/python-websockets/websockets |
| watchfiles | MIT | https://github.com/samuelcolvin/watchfiles |
| python-dotenv | BSD-3-Clause | https://github.com/theskumar/python-dotenv |
| PyYAML | MIT | https://pyyaml.org |
| click | BSD-3-Clause | https://github.com/pallets/click |
| AnyIO | MIT | https://github.com/agronholm/anyio |
| h11 | MIT | https://github.com/python-hyper/h11 |
| idna | BSD-3-Clause | https://github.com/kjd/idna |
| annotated-types, annotated-doc, typing-inspection | MIT | https://github.com/pydantic |
| typing-extensions | PSF-2.0 | https://github.com/python/typing_extensions |

Development only (tests; not shipped): pytest (MIT), HTTPX and httpcore (BSD-3-Clause), pluggy and iniconfig (MIT), packaging (Apache-2.0 or BSD-2-Clause), certifi (MPL-2.0).

## Browser assets

| Asset | Licence | How it is used |
|---|---|---|
| [Anek Tamil](https://fonts.google.com/specimen/Anek+Tamil) by Ek Type | SIL Open Font License 1.1 | Loaded from Google Fonts at runtime; not bundled |
| [Noto Sans Tamil](https://fonts.google.com/noto/specimen/Noto+Sans+Tamil), [Noto Serif Tamil](https://fonts.google.com/noto/specimen/Noto+Serif+Tamil) by Google | SIL Open Font License 1.1 | Loaded from Google Fonts at runtime; not bundled |
| [Lucide](https://lucide.dev) icons v1.88.0 | ISC (some icons MIT, from Feather) | A subset is embedded in `yaappu/static/icons.js`; licence text below |

## Images

These images are loaded from Wikimedia Commons at runtime. They are not stored in this repository.

| Image | Licence | Author |
|---|---|---|
| [Tamil palm-leaf manuscript of Tolkāppiyam](https://commons.wikimedia.org/wiki/File:Tamil_palm-leaf_manuscript_of_Tolk%C4%81ppiyam.jpg) | Public domain | த*உழவன் / tamilvu.org |
| [11th century Tevaram, 18th century palm leaf manuscript](https://commons.wikimedia.org/wiki/File:11th_century_Tevaram,_18th_century_palm_leaf_manuscript.jpg) | CC0 1.0 | Ms Sarah Welch |
| [1010 CE Brihadishwara Shiva Temple inscription, Thanjavur](https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_inscription,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Richard Mortel |

## Texts

The example poems are classical Tamil works in the public domain: Thirukkural, Puranaanuru, Kurunthokai, Silappathikaram, Kambaramayanam, Periyapuranam, Thiruppugazh and Moothurai, and the Bhakti and Sangam poems added later. The Malaipadukadam passages follow the line-numbered text on [Tamil Wikisource](https://ta.wikisource.org/wiki/மலைபடுகடாம்).

## Lucide licence

```
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
