# 配置示例

## `replace_pdf_text.py`

```json
{
  "fontfile": "C:/Windows/Fonts/simsun.ttc",
  "replacements": [
    {
      "page": 1,
      "rect": [64.68, 57.35, 97.80, 68.39],
      "new_text": "李晓明",
      "padding": [1, 1, 42, 1],
      "font_size": 10.5
    },
    {
      "page": 1,
      "search": "001",
      "occurrence": 1,
      "new_text": "26040001",
      "padding": [1, 1, 8, 1],
      "font_size": 10.5
    }
  ]
}
```

## `fill_pdf_from_excel.py`

`fill_pdf_from_excel.py` 不再内置默认字段映射，必须显式传入 `--mapping mapping.json`。

Excel 第一行列名由你的 `column_map` 决定，例如：

- `编号`
- `班级`
- `姓名`
- `性别`
- `年龄`

示例：

```json
{
  "column_map": {
    "编号": ["sample_id", "medical_id"],
    "班级": ["class_name"],
    "姓名": ["name"],
    "性别": ["gender"],
    "年龄": ["age"]
  },
  "field_specs": {
    "name": { "rect": [64, 56, 152, 70], "font_size": 10.5 },
    "sample_id": { "rect": [445, 56, 530, 70], "font_size": 10.5 },
    "gender": { "rect": [64, 74, 95, 87], "font_size": 10.5 },
    "class_name": { "rect": [258, 74, 360, 87], "font_size": 10.5 },
    "age": { "rect": [64, 90, 100, 103], "font_size": 10.5 },
    "medical_id": { "rect": [258, 90, 345, 103], "font_size": 10.5 }
  }
}
```
