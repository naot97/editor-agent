# Prompt 04 — Lint / Freshness check

**Tool:** Gemini 2.5 Pro
**Input:** Load `AGENTS.md` + `wiki/` + ngày hiện tại.
**Chạy định kỳ:** 1 lần/tuần.

---

## Prompt

```
Bạn là KB linter. Hôm nay là {YYYY-MM-DD}.

Input: AGENTS.md + wiki/ đã load.

Check từng asset theo rules AGENTS.md section 2 ("Freshness"):
- added trong 14 ngày gần nhất → nên là "fresh"
- last_seen_trending cách đây 14-30 ngày → nên là "aging"
- last_seen_trending > 30 ngày → nên là "expired"

Output 4 sections:

## 1. Status mismatches
Asset nào đang tag sai status (vd: tag fresh nhưng theo rule phải aging).
Format: `{id} — hiện: {status} → nên: {new_status} — lý do: ...`

## 2. Needs re-check (last_seen_trending stale)
Asset status=fresh nhưng last_seen_trending > 7 ngày trước.
→ Gợi ý: chạy Deep Research mini để verify còn trending không.

## 3. Gaps
Combo (emotion × context) nào KHÔNG có asset fresh nào?
Liệt kê tối đa 10 gap ưu tiên nhất.

## 4. Suggested ingest batch
Dựa vào gaps, viết 1 Deep Research prompt ngắn để ingest lấp đúng các gap đó.
```

## Sau khi chạy

1. Section 1 → update `status:` trong raw/ tương ứng (hoặc tạo `raw/corrections-YYYY-MM.md`)
2. Section 4 → copy prompt, chạy Deep Research → output bỏ vào `raw/trending-{new-month}.md`
3. Re-compile wiki bằng `02-compile-wiki.md`
