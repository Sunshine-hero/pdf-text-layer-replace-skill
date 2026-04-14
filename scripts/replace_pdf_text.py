import argparse
import json
import os

import fitz


def default_fontfile() -> str | None:
    candidates = [
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_rect(rect_like) -> fitz.Rect:
    if len(rect_like) != 4:
        raise ValueError(f"rect 必须是 4 个数字: {rect_like}")
    return fitz.Rect(*rect_like)


def expand_rect(rect: fitz.Rect, padding) -> fitz.Rect:
    if isinstance(padding, (int, float)):
        pad = [float(padding)] * 4
    else:
        if len(padding) != 4:
            raise ValueError(f"padding 必须是数字或 4 个数字: {padding}")
        pad = [float(x) for x in padding]
    return fitz.Rect(rect.x0 - pad[0], rect.y0 - pad[1], rect.x1 + pad[2], rect.y1 + pad[3])


def find_target_rect(page: fitz.Page, spec: dict) -> fitz.Rect:
    if "rect" in spec:
        return normalize_rect(spec["rect"])
    search = spec.get("search")
    if not search:
        raise ValueError("每条 replacement 必须提供 search 或 rect")
    rects = page.search_for(search)
    if not rects:
        raise ValueError(f"第 {page.number + 1} 页未找到文本: {search!r}")
    occurrence = int(spec.get("occurrence", 1))
    if occurrence < 1 or occurrence > len(rects):
        raise ValueError(f"第 {page.number + 1} 页文本 {search!r} 仅找到 {len(rects)} 处，occurrence={occurrence} 超出范围")
    return rects[occurrence - 1]


def draw_replacement(page: fitz.Page, rect: fitz.Rect, spec: dict, fontfile: str | None):
    new_text = spec["new_text"]
    fill = tuple(spec.get("fill", [1, 1, 1]))
    color = tuple(spec.get("color", [0, 0, 0]))
    fontsize = spec.get("font_size")
    if fontsize is None:
        fontsize = max(6, min(18, rect.height * 0.75))

    page.add_redact_annot(rect, fill=fill)
    page.apply_redactions(images=0, graphics=0, text=0)

    fontname = "helv"
    if fontfile:
        fontname = "user_cjk_font"
        page.insert_font(fontname=fontname, fontfile=fontfile)

    overflow = page.insert_textbox(
        rect,
        new_text,
        fontsize=fontsize,
        color=color,
        align=0,
        fontname=fontname,
    )
    if overflow < 0:
        page.insert_text(
            fitz.Point(rect.x0, rect.y0 + fontsize),
            new_text,
            fontsize=fontsize,
            color=color,
            fontname=fontname,
        )


def replace_text(input_pdf: str, output_pdf: str, config: dict):
    doc = fitz.open(input_pdf)
    fontfile = config.get("fontfile", default_fontfile())
    replacements = config.get("replacements", [])
    if not replacements:
        raise ValueError("配置文件里没有 replacements")
    for idx, spec in enumerate(replacements, 1):
        page_no = int(spec["page"]) - 1
        if page_no < 0 or page_no >= len(doc):
            raise ValueError(f"replacement #{idx} 页码超出范围: {spec['page']}")
        page = doc[page_no]
        rect = expand_rect(find_target_rect(page, spec), spec.get("padding", 0))
        draw_replacement(page, rect, spec, fontfile)
    doc.save(output_pdf)
    doc.close()


def list_matches(input_pdf: str, text: str):
    doc = fitz.open(input_pdf)
    found = 0
    for i, page in enumerate(doc, 1):
        rects = page.search_for(text)
        if rects:
            found += len(rects)
            print(f"第 {i} 页: {len(rects)} 处")
            for j, rect in enumerate(rects, 1):
                coords = ", ".join(f"{v:.2f}" for v in rect)
                print(f"  {j}. [{coords}]")
    doc.close()
    if not found:
        print("未找到匹配文本")


def build_parser():
    parser = argparse.ArgumentParser(description="按位置覆盖 PDF 文字")
    subparsers = parser.add_subparsers(dest="command", required=True)
    p_list = subparsers.add_parser("list", help="搜索文本并列出坐标")
    p_list.add_argument("input_pdf")
    p_list.add_argument("text")
    p_apply = subparsers.add_parser("apply", help="按配置执行替换")
    p_apply.add_argument("input_pdf")
    p_apply.add_argument("output_pdf")
    p_apply.add_argument("config")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "list":
        list_matches(args.input_pdf, args.text)
        return
    config = load_config(args.config)
    replace_text(args.input_pdf, args.output_pdf, config)
    print(f"已生成: {args.output_pdf}")


if __name__ == "__main__":
    main()
