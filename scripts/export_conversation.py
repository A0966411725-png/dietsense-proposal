# -*- coding: utf-8 -*-
"""把 Claude Code 對話紀錄（.jsonl）中某個時間點之後的對話整理成 Markdown 與 HTML。

    python scripts/export_conversation.py <transcript.jsonl> <since-UTC-ISO> <out-dir> [title]

- 保留使用者與 AI 的文字原文；AI 的工具操作各以一行摘要表示；截圖以［圖片］標示。
- 系統提示、子代理回報與工具輸出不收錄。
- 路徑中的使用者資料夾以 <repo>、<暫存資料夾> 代替。
"""
import html
import io
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

TZ = timezone(timedelta(hours=8))
REPO = r"D:\Claude code\do_in_classs_3"


def scrub(text):
    text = re.sub(r"C:[\\/]+Users[\\/]+[^\\/\s]+[\\/]+AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+[^\s\"']*?scratchpad", "<暫存資料夾>", text)
    text = re.sub(r"C:[\\/]+Users[\\/]+[^\\/\s]+[\\/]+\.claude[\\/]+projects[^\s\"']*", "<對話紀錄>", text)
    text = re.sub(r"C:[\\/]+Users[\\/]+[^\\/\s]+[\\/]+Downloads", "<下載資料夾>", text)
    text = text.replace(REPO, "<repo>").replace(REPO.replace("\\", "/"), "<repo>")
    return text


def local_time(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(TZ).strftime("%Y-%m-%d %H:%M")


def tool_line(block):
    name = block.get("name", "")
    inp = block.get("input", {}) or {}
    short = name.replace("mcp__Claude_Browser__", "瀏覽器・").replace("mcp__ccd_turn__", "").replace("mcp__", "")
    if name in ("Bash", "PowerShell"):
        detail = inp.get("description", "")
    elif name in ("Read", "Write", "Edit"):
        detail = inp.get("file_path", "")
    elif name == "WebSearch":
        detail = inp.get("query", "")
    elif name == "Agent":
        detail = inp.get("description", "")
    elif name == "AskUserQuestion":
        detail = "；".join(q.get("question", "") for q in inp.get("questions", []))
    elif name.endswith("computer"):
        detail = inp.get("action_summary") or inp.get("action", "")
    elif name.endswith("find"):
        detail = "尋找「%s」" % inp.get("query", "")
    elif name.endswith("navigate"):
        detail = inp.get("url", "")
    elif name in ("mcp__ccd_turn__update_plan", "mcp__ccd_turn__wrap_up", "ToolSearch", "SendUserFile", "Skill"):
        return None
    else:
        detail = ""
    detail = scrub(str(detail)).strip()
    return "`%s`%s" % (short, ("：" + detail) if detail else "")


def main():
    src, since, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    title = sys.argv[4] if len(sys.argv) > 4 else "對話紀錄"
    turns = []  # (role, time, [lines])
    last_ts = since
    with io.open(src, encoding="utf-8") as f:
        for raw in f:
            try:
                o = json.loads(raw)
            except ValueError:
                continue
            ts = o.get("timestamp", "")
            if not ts or ts < since or o.get("type") not in ("user", "assistant"):
                continue
            if o.get("isSidechain"):
                continue
            last_ts = max(last_ts, ts)
            content = (o.get("message") or {}).get("content")
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
            lines = []
            for b in blocks:
                t = b.get("type")
                if t == "text":
                    text = b.get("text", "")
                    m = re.match(r"\s*\[Image: source: ([^\]]+)\]", text)
                    if m:
                        img = Path(m.group(1).strip())
                        if img.is_file():
                            (out_dir / "images").mkdir(parents=True, exist_ok=True)
                            target = out_dir / "images" / img.name
                            target.write_bytes(img.read_bytes())
                            if lines and lines[-1] == ("text", "［圖片］"):
                                lines[-1] = ("text", "![截圖](images/%s)" % img.name)
                            else:
                                lines.append(("text", "![截圖](images/%s)" % img.name))
                        continue
                    if (not text.strip() or text.lstrip().startswith("<") or "system-reminder" in text
                            or "agent-message" in text or "Subagent hand-back" in text):
                        continue
                    lines.append(("text", scrub(text.strip())))
                elif t == "image":
                    lines.append(("text", "［圖片］"))
                elif t == "tool_use" and o["type"] == "assistant":
                    tl = tool_line(b)
                    if tl:
                        lines.append(("tool", tl))
                elif t == "tool_result":
                    c = b.get("content")
                    c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict))
                    m = re.search(r"The user answered: (.*?)(?: Read the answers|$)", c or "", flags=re.S)
                    if m:
                        lines.append(("text", "（回答選項）" + scrub(m.group(1).strip())))
            if not lines:
                continue
            role = "使用者" if o["type"] == "user" else "Claude"
            if turns and turns[-1][0] == role:
                turns[-1][2].extend(lines)
            else:
                turns.append([role, local_time(ts), lines])

    md = ["# %s" % title, "",
          "> 由 Claude Code 的對話紀錄自動整理（`scripts/export_conversation.py`）。",
          "> 使用者與 Claude 的文字為原文；Claude 的工具操作以「`工具`：說明」一行表示；截圖以［圖片］標示；系統提示與工具輸出不收錄。",
          "> 紀錄範圍：%s 起，至 %s。" % (local_time(since), local_time(last_ts)), ""]
    for role, t, lines in turns:
        md.append("## %s（%s）" % (role, t))
        md.append("")
        tools = []
        # 截圖的佔位字後面若緊接著實際圖片，就只保留圖片。
        lines = [ln for i, ln in enumerate(lines)
                 if not (ln == ("text", "［圖片］") and i + 1 < len(lines) and lines[i + 1][1].startswith("![截圖]"))]
        for kind, text in lines:
            if kind == "tool":
                tools.append(text)
                continue
            if tools:
                md.append("<details><summary>工具操作 %d 項</summary>\n\n%s\n\n</details>\n" % (len(tools), "\n".join("- " + x for x in tools)))
                tools = []
            md.append(text)
            md.append("")
        if tools:
            md.append("<details><summary>工具操作 %d 項</summary>\n\n%s\n\n</details>\n" % (len(tools), "\n".join("- " + x for x in tools)))
    text = "\n".join(md).rstrip() + "\n"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "DIC5-conversation.md").write_text(text, encoding="utf-8")

    page = """<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>%s</title>
<style>
@page { size: A4; margin: 14mm 13mm; }
body { font-family: "Microsoft JhengHei","Noto Sans TC",sans-serif; font-size: 10pt; line-height: 1.6; color: #1b1f24; max-width: 184mm; margin: 0 auto; }
h1 { font-size: 18pt; color: #12355b; } h2 { font-size: 11.5pt; margin: 14pt 0 4pt; padding: 3pt 7pt; border-radius: 3pt; break-after: avoid; }
h2.u { background: #fff1e3; color: #b85c0f; } h2.c { background: #eef4f0; color: #1f4d3a; }
blockquote { margin: 6pt 0; padding: 4pt 9pt; border-left: 3pt solid #e07a1f; background: #fff6ec; font-size: 9pt; }
table { border-collapse: collapse; width: 100%%; font-size: 8.5pt; margin: 5pt 0; } th, td { border: .6pt solid #cfdcd4; padding: 2pt 4pt; vertical-align: top; text-align: left; }
th { background: #1f4d3a; color: #fff; } code { font-family: Consolas, monospace; font-size: .9em; background: #f2f6fa; padding: 0 2pt; }
pre { background: #0f2238; color: #e8eef5; padding: 6pt 8pt; border-radius: 3pt; font-size: 8pt; white-space: pre-wrap; }
details { font-size: 8.5pt; color: #5b6670; margin: 2pt 0 6pt; } details[open] summary { margin-bottom: 2pt; }
</style></head><body><main id="out"></main>
<script type="text/plain" id="src">%s</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"></script>
<script>
document.getElementById("out").innerHTML = marked.parse(document.getElementById("src").textContent, { gfm: true });
document.querySelectorAll("h2").forEach(h => h.className = h.textContent.startsWith("使用者") ? "u" : "c");
document.querySelectorAll("details").forEach(d => d.open = true);
</script></body></html>""" % (html.escape(title), text.replace("</script", "<\\/script"))
    (out_dir / "DIC5-conversation.html").write_text(page, encoding="utf-8")
    print("turns:", len(turns), "| until:", local_time(last_ts))


if __name__ == "__main__":
    main()
