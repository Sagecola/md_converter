# Markdown to Document Converter

Windows 下的 Markdown 文档转换工具，支持导出为 Word（`.docx`）、PDF 和 HTML。

项目主脚本是 [md_converter.py](./md_converter.py)，不依赖第三方 Python 包；文档转换依赖 `pandoc`，PDF 导出额外依赖 `typst`。

## 功能

- 支持 `docx`、`pdf`、`html` 三种输出格式
- 支持 `all`，一次顺序导出全部格式
- 支持命令行模式和交互菜单模式
- Word 输出使用 [template.docx](./template.docx)
- PDF 输出使用 [template.typ](./template.typ)
- HTML 输出使用 [template.html.css](./template.html.css) 和 [template.html.header](./template.html.header)
- 提供一键打包脚本 [build_exe.bat](./build_exe.bat)，可将 `pandoc.exe` 和 `typst.exe` 一起打进单文件 exe
- 提供分发版说明文件 [使用说明.txt](./使用说明.txt)，打包时会自动复制到 `dist/`

## 目录

```text
md_converter/
├─ md_converter.py
├─ convert_md.bat
├─ build_exe.bat
├─ input.md
├─ 使用说明.txt
├─ template.docx
├─ template.typ
├─ template.html.css
├─ template.html.header
├─ README.md
└─ dist/
```

## 运行方式

直接运行 Python 脚本：

```bash
python md_converter.py input.md docx
python md_converter.py input.md pdf
python md_converter.py input.md html
python md_converter.py input.md all
```

不带参数运行时，会进入交互菜单：

```bash
python md_converter.py
```

也可以双击运行：

```text
convert_md.bat
```

## 输出规则

- 输出文件默认生成在输入 Markdown 文件所在目录
- 输出文件名固定为 `output.docx`、`output.pdf`、`output.html`
- HTML 导出默认包含目录（`--toc`）

## 依赖

源码运行时：

- Python 3.x
- Pandoc
- Typst，仅 PDF 导出需要

打包 EXE 时：

- PyInstaller
- `pandoc.exe`
- `typst.exe`

## 外部工具查找顺序

`pandoc.exe` 查找顺序：

1. 程序目录
2. `tools` 子目录
3. PyInstaller 单文件模式的临时解包目录
4. `D:\Pandoc\pandoc.exe`
5. `PATH`

`typst.exe` 查找顺序：

1. 程序目录
2. `tools` 子目录
3. PyInstaller 单文件模式的临时解包目录
4. `D:\typst\typst.exe`
5. `PATH`

## 打包 EXE

推荐直接使用项目内置脚本：

```bash
build_exe.bat
```

`build_exe.bat` 会自动：

- 查找 `pandoc.exe`
- 查找 `typst.exe`
- 使用 PyInstaller 生成单文件 `dist/md_converter.exe`
- 将模板文件一并打包
- 复制 `input.md` 到 `dist/`
- 复制 `使用说明.txt` 到 `dist/`

默认查找位置：

1. 项目根目录
2. `tools` 子目录
3. 系统 `PATH`

如果你想手动打包，也可以使用：

```bash
pyinstaller --clean --noconfirm --onefile --name "md_converter" ^
  --add-binary "pandoc.exe;." ^
  --add-binary "typst.exe;." ^
  --add-data "template.docx;." ^
  --add-data "template.typ;." ^
  --add-data "template.html.css;." ^
  --add-data "template.html.header;." ^
  md_converter.py
```

## 分发说明

如果使用 `build_exe.bat` 打包完成，可以直接分发 `dist` 目录中的文件。

- [md_converter.exe](./dist/md_converter.exe) 为单文件程序
- 对方机器不需要额外安装 Pandoc
- 对方机器不需要额外安装 Typst
- 只要保留 `dist` 目录中的模板、输入文件和说明文件即可直接使用

## 备注

- PDF 转换通过 `pandoc + typst` 完成
- HTML 样式面向浏览器阅读场景，和 Word / PDF 模板互不影响
- 如果 Markdown 未设置标题元数据，Pandoc 生成 HTML 时会提示默认使用 `input` 作为页面标题
