# Markdown 转文档转换工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

一个简单易用的 Windows 工具，可以将 Markdown 文件转换为格式美观的 Word（.docx）、PDF 和 HTML 文档。

## ✨ 功能特点

- 🚀 **开箱即用** - 打包版可内置 Pandoc 和 Typst，无需在目标电脑额外安装转换工具
- 📝 **支持常用 Markdown 格式**：
  - 六级标题、粗体、斜体、删除线
  - 有序/无序列表、任务清单
  - 表格（含对齐方式）
  - 代码块与行内代码
  - 引用块
  - LaTeX 数学公式
  - 超链接与图片
- 📄 **多格式导出** - 支持 Word（.docx）、PDF、HTML，也可以一次导出全部格式
- 🎨 **可自定义样式** - 分别通过 Word、Typst 和 HTML 模板控制输出效果
- 🇨🇳 **中文优化** - 模板针对中文排版和阅读习惯做了优化
- 🖱️ **双击运行** - 支持交互菜单，选择格式后自动生成输出文件
- 🖼️ **图片适配** - 自动处理 Typora 图片缩放，HTML 输出会内嵌本地图片，便于单文件分发

## 📥 下载使用

### 方式一：下载 Release（推荐）

访问 [Releases 页面](../../releases) 下载最新版本的 `md_converter.zip`。

解压后双击 `md_converter.exe`，按提示选择输出格式即可使用。

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/Sagecola/md_converter.git
cd md_converter

# 运行（需要安装 Python 3.x 和 Pandoc；PDF 导出还需要 Typst）
python md_converter.py
```

也可以直接指定输入文件和输出格式：

```bash
python md_converter.py input.md docx
python md_converter.py input.md pdf
python md_converter.py input.md html
python md_converter.py input.md all
```

## 🚀 快速开始

1. **编辑** `input.md` 文件，写入你的 Markdown 内容
2. **双击**运行 `md_converter.exe`
3. **选择**要导出的格式：
   - `1` = Word（.docx）
   - `2` = PDF
   - `3` = HTML
   - `4` = 全部格式
4. **获取**生成的 `output.docx`、`output.pdf` 或 `output.html`

### 自定义样式

如需修改输出文档样式：

1. 修改 `template.docx`，控制 Word 文档样式
2. 修改 `template.typ`，控制 PDF 文档样式
3. 修改 `template.html.css` 和 `template.html.header`，控制 HTML 页面样式
4. 保存模板后重新转换，新的输出文件会自动应用对应样式

## 📁 文件说明

```text
md_converter/
├── md_converter.exe              # 主程序（打包后生成，双击运行）
├── md_converter.py               # 源码脚本
├── convert_md.bat                # Windows 交互启动脚本
├── build_exe.bat                 # 一键打包脚本
├── input.md                      # 输入的 Markdown 文件
├── output.docx                   # 生成的 Word 文档（自动生成）
├── output.pdf                    # 生成的 PDF 文档（自动生成）
├── output.html                   # 生成的 HTML 文档（自动生成）
├── template.docx                 # Word 样式模板
├── template.typ                  # PDF 样式模板
├── template.html.css             # HTML 样式模板
├── template.html.header          # HTML 页眉模板
└── 使用说明.txt                  # 分发版详细使用说明
```

## 🙏 致谢

本项目最初的 Word 模板样式参考了 [Achuan-2/pandoc_docx_template](https://github.com/Achuan-2/pandoc_docx_template) 开源项目，感谢作者详细分享的 Pandoc 模板制作教程！

HTML 模板样式参考了 [blinkfox/typora-vue-theme](https://github.com/blinkfox/typora-vue-theme) 开源项目，这是一个类似 Vue 文档风格的 Typora Markdown 主题，感谢作者提供的清爽阅读样式参考。

## 🔨 自行构建

如需自行打包 exe，推荐直接运行项目内置脚本：

```bash
build_exe.bat
```

打包前请确保已经安装 PyInstaller，并且可以找到 `pandoc.exe` 和 `typst.exe`：

```bash
pip install pyinstaller
```

`build_exe.bat` 会自动查找以下位置：

1. 项目根目录
2. `tools` 子目录
3. 系统 `PATH`

也可以手动打包：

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

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

## 🤝 贡献

欢迎 Issue 和 PR！如果你在使用过程中遇到问题，或者有改进建议，请随时提出。

---

**祝使用愉快！** 🎉
