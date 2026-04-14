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

Excel 第一行建议使用这些列名：

- `编号`
- `班级`
- `姓名`
- `性别`
- `年龄`

一行对应 PDF 一页。
