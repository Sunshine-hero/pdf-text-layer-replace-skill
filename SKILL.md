---
name: pdf-text-layer-replace
description: 对自带文本层的 PDF 按固定坐标或按 Excel 行批量替换字段。适用于姓名、性别、年龄、编号、班级等表单字段覆盖重写、批量生成同模板 PDF、按页一行填充等场景。
---

# PDF Text Layer Replace

这个 skill 用于处理有文本层的 PDF，默认采用“遮盖原文字，再按坐标写入新文字”的方式修改内容，而不是 OCR。

## 适用场景

- 修改已有文本层 PDF 的少量字段
- 按 Excel 一行对应一页批量生成 PDF
- PDF 是固定模板，顶栏字段位置稳定
- 目标字段包括姓名、性别、年龄、编号、班级、病历号等

## 快速判断

优先确认文档是否有文本层：

```powershell
pdftotext input.pdf -
```

如果能直接导出可读文本，优先用本 skill，不要先走 OCR。

## 工作流

1. 判断 PDF 是否有文本层。
2. 抽取第一页或多页顶栏词块，确认模板字段坐标是否稳定。
3. 若只改少量字段，使用 `scripts/replace_pdf_text.py`。
4. 若按 Excel 批量填充，使用 `scripts/fill_pdf_from_excel.py`。
5. 抽查首尾页和中间页，确认字段已经替换成功。

## 单页/少量字段替换

先查坐标：

```powershell
py -3 .\scripts\replace_pdf_text.py list .\input.pdf 001
```

再按 JSON 配置替换：

```powershell
py -3 .\scripts\replace_pdf_text.py apply .\input.pdf .\output.pdf .\config.json
```

配置格式参考 `references/config_examples.md`。

## Excel 批量填充

`fill_pdf_from_excel.py` 不再内置默认字段映射。运行时必须传入 `--mapping`，显式定义：

- Excel 列名到 PDF 字段名的映射 `column_map`
- PDF 字段坐标和字号 `field_specs`

运行方式：

```powershell
py -3 .\scripts\fill_pdf_from_excel.py .\input.pdf .\data.xlsx .\output.pdf --mapping .\mapping.json
```

如需指定工作表：

```powershell
py -3 .\scripts\fill_pdf_from_excel.py .\input.pdf .\data.xlsx .\output.pdf --mapping .\mapping.json --sheet Sheet1
```

映射模板见：

- `references/fill_mapping.example.json`
- `references/config_examples.md`

脚本会输出一个 JSON 日志，记录：

- PDF 总页数
- Excel 总行数
- 实际处理页数
- 使用的映射文件
- 未映射的剩余 Excel 行

## 注意事项

- 这类处理通常是覆盖重写，不是修改 PDF 底层原字符。
- 复杂版面中，后几页文本提取顺序可能乱；校验时优先按字段搜索，不要只看整页纯文本顺序。
- 中文建议显式指定 Windows 中文字体，如 `simsun.ttc` 或 `msyh.ttc`。
- 如果字段长度明显变长，需要扩大对应矩形框宽度。

## 何时读取额外文件

- 需要命令示例时，读 `references/config_examples.md`
- 需要批量映射模板时，读 `references/fill_mapping.example.json`
- 需要直接执行时，调用 `scripts/replace_pdf_text.py`
- 需要按 Excel 批量填充时，调用 `scripts/fill_pdf_from_excel.py`
