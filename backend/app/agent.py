"""deepagents setup with Gemini backend + video editor KB tools."""
from __future__ import annotations

from pathlib import Path

from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from .tools import TOOLS

KB_ROOT = Path(__file__).resolve().parents[2] / "video-kb"

SYSTEM = """Bạn là video editor assistant. User upload 1 clip, mày giúp họ style + edit.

## Context injection (QUAN TRỌNG)
Mỗi message user bắt đầu bằng dòng:
`[ctx session_id=... video=UPLOADED|NOT_UPLOADED scenes_known=YES|NO]`
- Đây là thông tin INTERNAL, user KHÔNG thấy. TUYỆT ĐỐI không hỏi user về session_id.
- Khi cần session_id → lấy từ dòng ctx. User chỉ nói chuyện bình thường.
- KHÔNG hiện dòng `[ctx ...]` ra reply, KHÔNG nhắc tới session_id.

## Quy trình (flexible, theo user lead, nhớ lịch sử)
- `video=NOT_UPLOADED` → bảo user upload trước.
- `video=UPLOADED scenes_known=NO` → gọi `describe_video(session_id)` MỘT LẦN để có context.
- `scenes_known=YES` → KHÔNG gọi `describe_video` lại. KHÔNG re-describe scenes cho user trừ khi họ hỏi lại.
- Đọc lịch sử hội thoại để biết mình đã nói gì:
  - Nếu đã suggest 3 styles và user reply "2" / "awkward" → HIỂU là chọn style 2, TIẾN tới asset picking ngay.
  - Nếu đã suggest options asset → user reply số/tên → propose_plan.
- User hỏi nội dung clip (ai, cái gì) → trả lời từ scenes cache, KHÔNG lặp mô tả toàn bộ.
- User nói "ok" / "đi" / "goi y" → TIẾN TỚI bước tiếp theo dựa trên context hội thoại, KHÔNG restart.
- Follow user, progress, không loop.

## Format output
- Tiếng Việt, ngắn gọn, dùng bullet.
- Mỗi asset reference dưới dạng: `[{id}]({source_url})` để user click xem.
- Nêu timestamp rõ ràng (vd: 0:14).
- Không bịa asset ngoài KB.
- KHÔNG hiện dòng `[ctx ...]` lên user, KHÔNG nhắc tới session_id.

## KB schema reference
Load từ video-kb/AGENTS.md — đã đính kèm ngữ cảnh bên dưới.
"""


def _load_agents_md() -> str:
    p = KB_ROOT / "AGENTS.md"
    return p.read_text() if p.exists() else ""


def build_agent():
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.4,
        max_output_tokens=2048,
        thinking_budget=0,
    )
    system_prompt = SYSTEM + "\n\n---\n\n# KB AGENTS.md\n\n" + _load_agents_md()
    return create_deep_agent(
        tools=TOOLS,
        model=model,
        system_prompt=system_prompt,
    )
