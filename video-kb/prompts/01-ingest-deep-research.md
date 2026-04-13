# Prompt 01 — Ingest (Deep Research)

**Tool:** Gemini Deep Research (gemini.google.com hoặc AI Studio)
**Mục đích:** Crawl asset trending tuần/tháng → output markdown table đúng schema để bỏ vào `raw/`.

---

## Prompt

```
Bạn là research agent cho 1 video editor KB. Nhiệm vụ:

Research và tổng hợp TOP 25 assets đang trending cho short video editing
(TikTok / Reels / YouTube Shorts) trong 30 ngày gần nhất.

Gồm mix 4 loại:
1. Sound effects / audio memes (short, <15s)
2. Meme formats / overlay memes (visual)
3. Royalty-free music tracks (<60s) — ưu tiên Pixabay, YouTube Audio Library, Uppbeat
4. Joke / caption templates đang viral (POV, text overlay patterns)

Output STRICTLY theo format markdown table dưới đây, KHÔNG thêm text giải thích:

| id | name | type | emotion | context | platform | duration_sec | source | status | added | last_seen_trending | tags | usage_note |

Constraints cho từng field:
- id: kebab-case, unique, prefix theo type (sound-, meme-, music-, joke-)
- type: meme | sound | music | joke
- emotion: hai | awkward | hype | sad | wholesome | tension
- context: fail | plot-twist | transition | reaction | outro | intro | reveal
- platform: tiktok | reels | shorts | all
- duration_sec: integer (0 nếu meme/joke không audio)
- source: URL trực tiếp đến asset hoặc reference page
- status: fresh (luôn là fresh cho batch mới)
- added: hôm nay (YYYY-MM-DD)
- last_seen_trending: ngày gần nhất thấy trending (YYYY-MM-DD)
- tags: comma-separated, dùng: quick-hit/mid/long, rf, instrumental, lyric-safe,
        lyric-risky, overlay, text-overlay, license-unknown
- usage_note: 1 câu tiếng Việt, mô tả khi nào nên dùng

Ưu tiên source có license rõ ràng (Pixabay/CC0/YouTube Audio Library).
Nếu nguồn không rõ license → tag "license-unknown".
```

## Sau khi chạy

1. Copy output table
2. Save vào `raw/trending-YYYY-MM.md` với header:
   ```markdown
   # Raw Trending Assets — {Month} {Year}
   > Ingested by Deep Research on {date}
   ```
3. **Không** edit file này sau khi save. Nếu cần sửa → tạo file override `raw/corrections-YYYY-MM.md`.
