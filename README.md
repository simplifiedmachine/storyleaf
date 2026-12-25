# Storyleaf

An offline Android app for learning languages by reading graded stories in Spanish (A2), Mandarin (HSK 1), Japanese (N2) and Korean (TOPIK 2). You can tap any word for its meaning, reading and grammar, sort words into Learn and Learned, review them as flashcards and listen to every sentence in a natural recorded voice.

## Layout
| Path | What it is |
|---|---|
| `content/<lang>.txt` | Stories: `@ id | title | English title | genre | cover`, then `sentence || translation` lines and `? question | options… | answer` lines |
| `content/<lang>_gloss.txt` | Glossary: `word = meaning | note` (Chinese: `word [pinyin] = meaning`) |
| `tools/parse.py` | Tokenizers: fugashi/UniDic (Japanese chunks and readings), jieba (Chinese), words (Spanish), eojeol (Korean) |
| `tools/build.py` | Builds `app/data.js` and the audio job list; reports any word missing from a glossary; generates Korean grammar breakdowns with Kiwi |
| `tools/render_audio.py` | Records missing sentence and word audio (Supertonic 3 for es/ja/ko, Kokoro for zh) as 16 kbps Opus |
| `app/` | The app: `index.html`, generated `data.js`, fonts, `audio/` |
| `android/` | SDK-free Android builder shared with Still Water |
| `app.json` | Package, label, **version code and version name** |
| `store/` | Play listing text and graphics |

## Adding stories
1. Append stories to `content/<lang>.txt`.
2. Run `python3 tools/build.py`. It lists every word that has no glossary entry yet.
3. Add those words to `content/<lang>_gloss.txt` and run it again until nothing is missing.
4. Run `python3 tools/render_audio.py 0 1`. It only records clips that don't exist yet.

Tool setup: `pip install fugashi unidic-lite jieba pypinyin kiwipiepy sherpa-onnx soundfile numpy`, plus ffmpeg. Put the two TTS models (sherpa-onnx `tts-models` release assets `sherpa-onnx-supertonic-3-tts-int8-2026-05-11` and `kokoro-int8-multi-lang-v1_1`) in `models/`.

## Building and releasing
```bash
KEYSTORE=/secure/place/storyleaf.p12 KEY_ALIAS=storyleaf KEY_PASS=... ./build.sh
```
Bump `versionCode`/`versionName` in `app.json`, add a `CHANGELOG.md` entry, build, upload the `.aab`, then tag (`git tag v1.1`).

## Credits
Voices: Supertonic 3 by Supertone (OpenRAIL-M), Kokoro-82M (Apache 2.0), run with sherpa-onnx. Folk tales and classics are retold from public-domain sources.

## Downloads
The latest signed APK is in `dist/` (e.g. `dist/storyleaf-1.1.apk`). Open it on an Android phone to install.
