# Prompt 03 — Query from Editor

**Tool:** Gemini 2.5 Pro (hoặc Flash cho tốc độ)
**Input:** Load `AGENTS.md` + toàn bộ `wiki/` vào context.
**Use:** Khi đang edit 1 clip thực tế, cần suggestion nhanh.

---

## Prompt template

```
Bạn là assistant cho video editor. Context KB đã load (wiki/ + AGENTS.md).

Tôi đang edit clip sau:

- **Nội dung:** {mô tả clip — VD: "mình đang nấu mì, đổ hết nước sôi ra sàn"}
- **Emotion chủ đạo:** {hai | awkward | hype | sad | wholesome | tension}
- **Context chính:** {fail | plot-twist | transition | reaction | outro | intro | reveal}
- **Platform:** {tiktok | reels | shorts}
- **Duration total:** {X} giây
- **Cần:** {vd: "1 sound effect cho moment fail, 1 meme overlay, 1 nhạc nền outro"}

Yêu cầu output theo AGENTS.md section 5:
- Mỗi asset type suggest 3 options (nếu KB có đủ)
- Ưu tiên fresh > aging > expired
- Nếu không đủ fresh cho combo emotion×context → nói rõ gap + fallback
- Cuối response: 1 dòng "Edit flow gợi ý:" mô tả nên ghép theo thứ tự nào

KHÔNG invent asset không có trong wiki. Nếu gap → nói rõ và suggest ingest thêm.
```

## Ví dụ fill

```
- **Nội dung:** Tôi cố gắng flex cách pha cà phê pour-over, và rồi tôi làm đổ hết
- **Emotion chủ đạo:** hai (pha chút awkward)
- **Context chính:** fail
- **Platform:** tiktok
- **Duration total:** 22 giây
- **Cần:** 1 sound effect hype cho đoạn intro flex, 1 sound effect fail khi đổ, 1 meme overlay cho reaction, 1 nhạc nền outro
```
