# Prompt 02 — Compile Wiki

**Tool:** Gemini 2.5 Pro (AI Studio, large context)
**Input:** Load toàn bộ `AGENTS.md` + tất cả file trong `raw/` vào context.
**Output:** Structured wiki markdown.

---

## Prompt

```
Bạn là KB compiler. Input gồm:
1. AGENTS.md — schema và rules
2. Tất cả file trong raw/ — immutable source data

Nhiệm vụ: COMPILE thành wiki markdown theo đúng structure trong AGENTS.md section 3.

Output format: Trả về từng file theo block dưới đây, có thể copy-paste được:

=== FILE: wiki/INDEX.md ===
{content}

=== FILE: wiki/by-emotion/hai.md ===
{content}

=== FILE: wiki/by-emotion/hype.md ===
{content}

... (tất cả emotion có trong data)

=== FILE: wiki/by-context/{context}.md ===
{content}

... (tất cả context có trong data)

=== FILE: wiki/by-platform/{platform}.md ===
{content}

... (skip platform=all, chỉ tạo file cho tiktok/reels/shorts)

Rules quan trọng:
- INDEX.md: sort fresh trước, trong mỗi group sort `added` desc
- Mỗi asset xuất hiện ở NHIỀU view — không dedupe
- Apply rules duration tagging từ AGENTS.md section 2 khi compile
- Nếu thấy raw data THIẾU field required → list ở cuối INDEX.md dưới section "Data Issues"
- Thêm section "Gaps" ở cuối INDEX.md — liệt kê combo (emotion × context) chưa có asset fresh
- KHÔNG invent asset mới. Chỉ reorganize từ raw/.
```

## Sau khi chạy

1. Copy từng block `=== FILE: ... ===` vào đúng path
2. Chạy prompt `04-lint-expired.md` để verify freshness logic đúng
3. Commit wiki/ vào git (raw/ cũng commit nhưng treat immutable)
