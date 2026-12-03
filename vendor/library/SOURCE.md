# vendor/library

The subset of the style library this film uses, copied without modification from
[assets-library-and-reference-style](https://github.com/gdboy8777-source/assets-library-and-reference-style)
at commit `f18932276c54f8bb309ad5c3da8f4ca8572ce236` (`v1.1.0-production-pack`). The upstream git blob id of every
copied file is listed below and was checked against the upstream tree when the file was copied.
`SHA256SUMS` is checked by `scripts/check_vendor.py` on every validation run.

The library imports `cairosvg`. The approved character, environment and key-scene sheets were rasterised with
**resvg** (the `resvg-py` wheel), not with CairoSVG, so that a film frame of an approved picture is the approved
picture pixel for pixel. `shim/cairosvg.py` is this film's own stand-in: it keeps the `svg2png(bytestring=...)`
call the library makes and renders it with resvg. Nothing else in the library is changed.

| File | Upstream git blob | Bytes |
|---|---|---|
| `assets/characters/baseline-v4/cast_manifest.json` | `39561bd7459a1a1635c696f7c2b5f978da34bbb6` | 5,148 |
| `assets/fonts/DejaVuSans-LICENSE.txt` | `b3d93a1235a82213fbc451853317c40e62ed9272` | 3,859 |
| `assets/fonts/DejaVuSans.ttf` | `1728e9ec32bad1522771b4e5d3d05149e7b06a88` | 759,720 |
| `assets/fonts/NotoSansBengali-OFL.txt` | `d11cac69316ec3d80e5aff86e4a2dba4114cca2b` | 4,383 |
| `assets/fonts/NotoSansBengali.ttf` | `25e13e26dc15c4933f8fe49c9efcda54152349db` | 463,668 |
| `shim/cairosvg.py` | — (written for this film) | — |
| `src/animation.py` | `35a7aae001f83151d076506c50e15de100090f45` | 15,749 |
| `src/audited_face_v4.py` | `a344b2e0715e546cec7bacb8415f17c4d0325683` | 7,519 |
| `src/environments.py` | `47f37d925fa0c2091e9e0b27d730dac76277f186` | 45,453 |
| `src/hair_construction_v4.py` | `b773d0a79358434b4b07e48cad93977b5c48bbec` | 4,273 |
| `src/models.py` | `b3a99ac06ea9ea8e19445969002664be7c8002c1` | 21,016 |
| `src/presentation.py` | `279b2827482d04c7e27a28b9dfabd99e2ef4f781` | 1,702 |
| `src/stage_primitives.py` | `792078cf3ea4796f0a5793967a0702d5f6bb77a4` | 8,636 |

Fonts: Noto Sans Bengali (SIL Open Font License 1.1) and DejaVu Sans (Bitstream Vera / DejaVu licence); both
licence texts are kept beside the fonts.
