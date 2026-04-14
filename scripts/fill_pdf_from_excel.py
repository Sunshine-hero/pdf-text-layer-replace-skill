import argparse
import json
from pathlib import Path

import fitz
from openpyxl import load_workbook


DEFAULT_FIELD_SPECS = {
    "name": {"rect": [64, 56, 152, 70], "font_size": 10.5},
    "sample_id": {"rect": [445, 56, 530, 70], "font_size": 10.5},
    "gender": {"rect": [64, 74, 95, 87], "font_size": 10.5},
    "class_name": {"rect": [258, 74, 360, 87], "font_size": 10.5},
    "age": {"rect": [64, 90, 100, 103], "font_size": 10.5},
    "medical_id": {"rect": [258, 90, 345, 103], "font_size": 10.5},
}

DEFAULT_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]


def choose_fontfile() -> str | None:
    for path in DEFAULT_FONT_CANDIDATES:
        if Path(path).exists():
            return path
    return None


def stringify(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def read_rows(excel_path: Path, sheet_name: str | None = None) -> list[dict]:
    wb = load_workbook(excel_path, data_only=True)
    ws = wb[sheet_name] if sheet_name else wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    headers = [stringify(v).strip() for v in rows[0]]
    data_rows = []
    for idx, row in enumerate(rows[1:], start=2):
        item = {headers[i]: row[i] for i in range(len(headers))}
        item["_excel_row"] = idx
        data_rows.append(item)
    return data_rows


def load_mapping(mapping_path: Path) -> tuple[dict, dict]:
    data = json.loads(mapping_path.read_text(encoding="utf-8"))
    column_map = data.get("column_map")
    if not isinstance(column_map, dict) or not column_map:
        raise ValueError("mapping.json 必须提供非空 column_map")

    field_specs = dict(DEFAULT_FIELD_SPECS)
    custom_field_specs = data.get("field_specs", {})
    if custom_field_specs:
        if not isinstance(custom_field_specs, dict):
            raise ValueError("field_specs 必须是对象")
        field_specs.update(custom_field_specs)

    for excel_col, field_names in column_map.items():
        if not isinstance(field_names, list) or not field_names:
            raise ValueError(f"column_map[{excel_col!r}] 必须是非空数组")
        for field_name in field_names:
            spec = field_specs.get(field_name)
            if not spec:
                raise ValueError(f"field_specs 中缺少字段定义: {field_name!r}")
            rect = spec.get("rect")
            if not isinstance(rect, list) or len(rect) != 4:
                raise ValueError(f"field_specs[{field_name!r}].rect 必须是 4 个数字")

    return column_map, field_specs


def ensure_font(page: fitz.Page, fontfile: str | None) -> str:
    if fontfile:
        fontname = "user_fill_font"
        page.insert_font(fontname=fontname, fontfile=fontfile)
        return fontname
    return "helv"


def write_text(
    page: fitz.Page,
    rect: fitz.Rect,
    text: str,
    font_size: float,
    fontname: str,
    fontfile: str | None,
):
    page.add_redact_annot(rect, fill=(1, 1, 1))
    page.apply_redactions(images=0, graphics=0, text=0)
    insert_kwargs = {"fontsize": font_size, "color": (0, 0, 0), "align": 0, "fontname": fontname}
    if fontfile:
        insert_kwargs["fontfile"] = fontfile
    overflow = page.insert_textbox(rect, text, **insert_kwargs)
    if overflow < 0:
        point_kwargs = {"fontsize": font_size, "color": (0, 0, 0), "fontname": fontname}
        if fontfile:
            point_kwargs["fontfile"] = fontfile
        page.insert_text(fitz.Point(rect.x0, rect.y0 + font_size), text, **point_kwargs)


def fill_page(
    page: fitz.Page,
    row: dict,
    column_map: dict,
    field_specs: dict,
    fontfile: str | None,
):
    fontname = ensure_font(page, fontfile)
    for excel_col, field_names in column_map.items():
        value = stringify(row.get(excel_col, "")).strip()
        for field_name in field_names:
            spec = field_specs[field_name]
            font_size = float(spec.get("font_size", 10.5))
            write_text(page, fitz.Rect(*spec["rect"]), value, font_size, fontname, fontfile)


def process(
    pdf_path: Path,
    excel_path: Path,
    mapping_path: Path,
    output_pdf: Path,
    output_log: Path,
    sheet_name: str | None,
):
    rows = read_rows(excel_path, sheet_name=sheet_name)
    column_map, field_specs = load_mapping(mapping_path)
    doc = fitz.open(pdf_path)
    fontfile = choose_fontfile()
    page_count = len(doc)
    usable = min(page_count, len(rows))

    for page_index in range(usable):
        fill_page(doc[page_index], rows[page_index], column_map, field_specs, fontfile)

    doc.save(output_pdf)
    doc.close()

    report = {
        "pdf_pages": page_count,
        "excel_rows": len(rows),
        "processed_pages": usable,
        "sheet_name": sheet_name or "first_sheet",
        "mapping_file": str(mapping_path),
        "unmapped_excel_rows": rows[usable:],
    }
    output_log.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已生成: {output_pdf}")
    print(f"日志: {output_log}")


def build_parser():
    parser = argparse.ArgumentParser(description="按 Excel 每行数据批量填写 PDF 每一页")
    parser.add_argument("pdf_path")
    parser.add_argument("excel_path")
    parser.add_argument("output_pdf")
    parser.add_argument("--mapping", required=True, dest="mapping_path", help="字段映射 JSON 文件")
    parser.add_argument("--sheet", dest="sheet_name")
    parser.add_argument("--log", dest="output_log")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    output_pdf = Path(args.output_pdf)
    output_log = Path(args.output_log) if args.output_log else output_pdf.with_suffix(".json")
    process(
        Path(args.pdf_path),
        Path(args.excel_path),
        Path(args.mapping_path),
        output_pdf,
        output_log,
        args.sheet_name,
    )


if __name__ == "__main__":
    main()
