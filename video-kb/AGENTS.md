# Video Editor KB — Schema & Rules

Đây là "luật chơi" cho bất kỳ LLM nào đọc/compile/maintain KB này.
Karpathy-style: raw/ là immutable sources, wiki/ là compiled knowledge, file này là schema.

---

## 1. Asset Entry Format

Mỗi asset (meme / sound / music / joke) **phải** có đủ các field sau:

| Field | Required | Values |
|---|---|---|
| `id` | yes | slug kebab-case, unique (vd: `sound-bruh-2024`) |
| `name` | yes | tên hiển thị ngắn |
| `type` | yes | `meme` \| `sound` \| `music` \| `joke` |
| `emotion` | yes | `hai` \| `awkward` \| `hype` \| `sad` \| `wholesome` \| `tension` |
| `context` | yes | `fail` \| `plot-twist` \| `transition` \| `reaction` \| `outro` \| `intro` \| `reveal` |
| `platform` | yes | `tiktok` \| `reels` \| `shorts` \| `all` |
| `duration_sec` | if sound/music | số giây (integer) |
| `source` | yes | URL gốc hoặc reference |
| `status` | yes | `fresh` \| `aging` \| `expired` |
| `added` | yes | YYYY-MM-DD |
| `last_seen_trending` | no | YYYY-MM-DD |
| `tags` | no | array tag tự do |
| `usage_note` | no | 1 câu mô tả khi nào nên dùng |

---

## 2. Rules

**Duration tagging (sound/music):**
- `duration_sec < 5` → thêm tag `quick-hit`
- `duration_sec 5-15` → thêm tag `mid`
- `duration_sec > 15` → thêm tag `long`

**Freshness:**
- `added` trong 14 ngày gần nhất → `fresh`
- `last_seen_trending` cách đây 14-30 ngày → `aging`
- `last_seen_trending` > 30 ngày → `expired` (vẫn giữ trong KB nhưng không recommend mặc định)

**Music lyrics:**
- Music có lyric → tag `lyric-safe` hoặc `lyric-risky` (nếu có từ nhạy cảm)
- Music không lyric → tag `instrumental`

**Copyright:**
- Nếu không rõ license → tag `license-unknown`, KHÔNG recommend cho content commercial
- Royalty-free/CC0 → tag `rf`

---

## 3. Wiki Output Format

Khi compile raw → wiki, LLM phải:

1. **`wiki/INDEX.md`** — bảng master tất cả asset, sorted by `status` (fresh trước) rồi `added` (mới trước).
2. **`wiki/by-emotion/{emotion}.md`** — group theo emotion. Trong mỗi file sort theo context.
3. **`wiki/by-context/{context}.md`** — group theo use case.
4. **`wiki/by-platform/{platform}.md`** — group theo platform (skip `all` — không cần file riêng).

Mỗi asset xuất hiện ở **nhiều** file (cross-reference) — không cần dedupe giữa các view.

Format của 1 entry trong wiki:

```markdown
### {name} `{id}`
- **Type:** {type} · **Duration:** {duration_sec}s · **Status:** {status}
- **Dùng khi:** {usage_note}
- **Tags:** `{tag1}` `{tag2}` ...
- **Source:** [link]({source})
- **Added:** {added} · **Last trending:** {last_seen_trending}
```

---

## 4. Ingest Rules (raw/)

- File trong `raw/` là **immutable** — LLM không được sửa, chỉ đọc.
- Naming: `raw/trending-YYYY-MM.md` cho batch theo tháng, `raw/curated-{topic}.md` cho curated set.
- Format raw: markdown table có đủ các field required ở mục 1.

---

## 5. Query Response Format

Khi editor query, LLM phải trả về:

```
### Suggestion cho clip: {context}

1. **{asset_name}** ({type}) — {usage_note}
   Source: {link} · Duration: {X}s · Status: {status}

2. ...
```

Ưu tiên `fresh` > `aging` > `expired`. Nếu không đủ assets fresh, mới fallback aging.
Luôn trả về **ít nhất 3 options per asset type** nếu KB có đủ.
