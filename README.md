# pdf-text-layer-replace-skill

一个用于处理`有文本层 PDF`的 Codex skill。

支持两类工作：

- 按坐标或按已知原文定位，覆盖替换 PDF 中的文字
- 按 Excel 一行对应一页，批量填充固定模板 PDF

这个 skill 适合姓名、性别、年龄、编号、病历号、班级、科室这类表单字段的批量替换，不依赖 OCR。

## 能力

### 1. 单页或少量字段替换

脚本：`scripts/replace_pdf_text.py`

典型用途：

- 修改 PDF 某几页的姓名、编号、日期
- 先按原文字搜索坐标，再覆盖写入新文字
- 直接指定矩形区域覆盖写入

示例：

```powershell
py -3 .\scripts\replace_pdf_text.py list .\input.pdf 001
py -3 .\scripts\replace_pdf_text.py apply .\input.pdf .\output.pdf .\config.json
```

## 2. Excel 批量填充 PDF

脚本：`scripts/fill_pdf_from_excel.py`

典型用途：

- Excel 一行对应 PDF 一页
- 批量生成同模板 PDF
- 按自定义字段映射写入页面固定区域

注意：

- `fill_pdf_from_excel.py` 不内置默认字段映射
- 必须通过 `--mapping` 传入映射文件

示例：

```powershell
py -3 .\scripts\fill_pdf_from_excel.py .\input.pdf .\data.xlsx .\output.pdf --mapping .\mapping.json
```

指定工作表：

```powershell
py -3 .\scripts\fill_pdf_from_excel.py .\input.pdf .\data.xlsx .\output.pdf --mapping .\mapping.json --sheet Sheet1
```

## 映射文件

映射文件需要定义两部分：

- `column_map`
  - Excel 列名映射到 PDF 字段名
- `field_specs`
  - 每个 PDF 字段的坐标和字号

示例文件：

- `references/fill_mapping.example.json`
- `references/config_examples.md`

## 目录结构

```text
.
├─ SKILL.md
├─ README.md
├─ agents/
│  └─ openai.yaml
├─ scripts/
│  ├─ replace_pdf_text.py
│  └─ fill_pdf_from_excel.py
└─ references/
   ├─ config_examples.md
   └─ fill_mapping.example.json
```

## 依赖

需要本机可用：

- Python 3
- `PyMuPDF`
- `openpyxl`

推荐环境：

- Windows
- 已安装中文字体，如 `simsun.ttc` 或 `msyh.ttc`

## 如何判断是否适用

先测试 PDF 是否有文本层：

```powershell
pdftotext input.pdf -
```

如果能直接导出可读文字，就适合用这个 skill。  
如果 PDF 本质是扫描图片，应先考虑 OCR 工作流。
