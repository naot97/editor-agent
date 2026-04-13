# Video Editor KB — Prototype

Karpathy-style LLM-compiled knowledge base cho short video editing.
Chứa meme, sound, music, joke có tag đầy đủ để AI suggest khi edit clip.

## Structure

```
video-kb/
├── AGENTS.md            ← schema + rules (đọc đầu tiên)
├── raw/                 ← sources immutable (LLM chỉ đọc)
├── wiki/                ← LLM-compiled structured KB
│   ├── INDEX.md
│   ├── by-emotion/
│   ├── by-context/
│   └── by-platform/
└── prompts/             ← 4 prompt template cho pipeline
    ├── 01-ingest-deep-research.md
    ├── 02-compile-wiki.md
    ├── 03-query-editor.md
    └── 04-lint-expired.md
```

## Quickstart (manual, 1 buổi)

Tất cả chạy trong **Google AI Studio** với Gemini 2.5 Pro (free tier đủ test).

### 1. Ingest (có thể skip nếu dùng seed data sẵn)

- Mở Gemini Deep Research
- Copy prompt từ `prompts/01-ingest-deep-research.md`
- Paste, đợi output
- Save vào `raw/trending-YYYY-MM.md`

### 2. Compile wiki

- Mở Google AI Studio với Gemini 2.5 Pro
- Upload / paste vào context: `AGENTS.md` + toàn bộ `raw/*.md`
- Copy prompt từ `prompts/02-compile-wiki.md`
- Copy từng block `=== FILE: ... ===` trong output vào đúng path `wiki/`

### 3. Query thử

- New chat, load `AGENTS.md` + toàn bộ `wiki/`
- Fill template trong `prompts/03-query-editor.md` với clip thực tế
- Verify output: 3 options/type, respect fresh priority, có edit flow

### 4. Lint định kỳ

- 1 lần/tuần: chạy `prompts/04-lint-expired.md`
- Update status trong raw/ → re-compile wiki

## Seed data

Prototype có sẵn **12 assets** mẫu trong `raw/trending-2026-04.md` và wiki/ đã compile — đủ để test query ngay mà không cần chạy step 1.

Thử query ngay:

```
Clip: "mình cố flex pour-over coffee và làm đổ hết"
Emotion: hai + awkward · Context: fail · Platform: tiktok · 22s
Cần: sound hype cho intro, sound fail khi đổ, meme overlay reaction, nhạc nền outro
```

Expected: suggestion gồm `sound-airhorn` (hype/intro), `sound-bruh-classic` hoặc `sound-oh-no` (fail), `meme-side-eye-chloe` (reaction), `sound-mission-failed` (outro hài).

## Next steps (sau khi prototype validated)

- Script Python auto run ingest → compile → lint weekly
- Copyright check layer (tự động scan license tag)
- Integrate vào CapCut / Premiere plugin (output trực tiếp timeline marker)
- Multimodal: Gemini nghe audio file thật → auto-generate tags

## Pattern reference

- [Karpathy — LLM-compiled KB](https://github.com/karpathy) — raw/ + wiki/ + AGENTS.md pattern
