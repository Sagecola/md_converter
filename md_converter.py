from html.parser import HTMLParser
import os
import re
import subprocess
import sys


def get_app_dir():
    """
    获取程序运行目录。

    参数:
    无。

    返回:
    str: 当前脚本或 exe 所在目录。
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def get_bundled_dir():
    """
    获取 PyInstaller 单文件模式解包后的临时目录。
    参数:
    无。
    返回:
    str: 若当前为打包后的 exe，则返回 _MEIPASS 目录；否则返回空字符串。
    """
    return getattr(sys, "_MEIPASS", "")


APP_DIR = get_app_dir()
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BUNDLED_DIR = get_bundled_dir()
DEFAULT_INPUT_MD = os.path.join(APP_DIR, "input.md")


def find_existing_path(path_list):
    """
    从候选路径中返回第一个存在的路径。

    参数:
    path_list (list[str]): 候选路径列表。

    返回:
    str: 已存在的路径；若都不存在则返回空字符串。
    """
    for path in path_list:
        if path and os.path.exists(path):
            return path
    return ""


def find_executable(executable_name, extra_paths):
    """
    查找可执行文件路径。

    参数:
    executable_name (str): 可执行文件名称，支持带或不带 .exe。
    extra_paths (list[str]): 优先检查的额外路径列表。

    返回:
    str: 可执行文件完整路径；未找到则返回空字符串。
    """
    direct_path = find_existing_path(extra_paths)
    if direct_path:
        return direct_path

    candidates = [executable_name]
    if not executable_name.lower().endswith(".exe"):
        candidates.append(f"{executable_name}.exe")

    for path_dir in os.environ.get("PATH", "").split(os.pathsep):
        if not path_dir:
            continue
        for candidate in candidates:
            full_path = os.path.join(path_dir, candidate)
            if os.path.exists(full_path):
                return full_path

    return ""


def get_template_path(file_name):
    """
    获取模板文件路径。

    参数:
    file_name (str): 模板文件名。

    返回:
    str: 模板文件路径；若不存在则返回空字符串。
    """
    return find_existing_path(
        [
            os.path.join(APP_DIR, file_name),
            os.path.join(SCRIPT_DIR, file_name),
            os.path.join(BUNDLED_DIR, file_name),
        ]
    )


def create_inline_html_header(css_template, output_html_file):
    """
    生成用于内联 HTML 样式的临时头部文件。
    参数:
    css_template (str): CSS 模板文件路径。
    output_html_file (str): HTML 输出文件路径，用于生成临时文件名。
    返回:
    str: 临时头部文件路径；失败时返回空字符串。
    """
    if not css_template:
        print("错误: 未找到 HTML 样式模板 template.html.css。")
        return ""
    if not os.path.exists(css_template):
        print(f"错误: HTML 样式模板不存在: {css_template}")
        return ""

    temp_header_name = f".{os.path.splitext(os.path.basename(output_html_file))[0]}_inline_style.html"
    temp_header_path = os.path.join(os.path.dirname(os.path.abspath(output_html_file)), temp_header_name)

    try:
        with open(css_template, "r", encoding="utf-8") as css_file:
            css_content = css_file.read()

        with open(temp_header_path, "w", encoding="utf-8") as temp_header_file:
            temp_header_file.write("<style>\n")
            temp_header_file.write(css_content)
            temp_header_file.write("\n</style>\n")

        return temp_header_path
    except Exception as error:
        print(f"错误: 生成 HTML 内联样式失败: {error}")
        return ""


PANDOC_EXE = find_executable(
    "pandoc.exe",
    [
        os.path.join(APP_DIR, "pandoc.exe"),
        os.path.join(APP_DIR, "tools", "pandoc.exe"),
        os.path.join(BUNDLED_DIR, "pandoc.exe"),
        os.path.join(BUNDLED_DIR, "tools", "pandoc.exe"),
        r"D:\Pandoc\pandoc.exe",
    ],
)

TYPST_EXE = find_executable(
    "typst.exe",
    [
        os.path.join(APP_DIR, "typst.exe"),
        os.path.join(APP_DIR, "tools", "typst.exe"),
        os.path.join(BUNDLED_DIR, "typst.exe"),
        os.path.join(BUNDLED_DIR, "tools", "typst.exe"),
        r"D:\typst\typst.exe",
    ],
)

REFERENCE_TEMPLATE = get_template_path("template.docx")
TYPST_TEMPLATE = get_template_path("template.typ")
HTML_CSS_TEMPLATE = get_template_path("template.html.css")
HTML_HEADER_TEMPLATE = get_template_path("template.html.header")
TARGET_CONTENT_WIDTH_PX = 860


class ImgTagParser(HTMLParser):
    """
    解析单个 HTML img 标签。

    参数:
    无。

    返回:
    无。
    """
    def __init__(self):
        super().__init__()
        self.attrs = {}

    def handle_starttag(self, tag, attrs):
        """
        处理开始标签。

        参数:
        tag (str): 标签名称。
        attrs (list[tuple[str, str]]): 标签属性列表。

        返回:
        无。
        """
        if tag.lower() == "img" and not self.attrs:
            self.attrs = {name.lower(): value or "" for name, value in attrs}

    def handle_startendtag(self, tag, attrs):
        """
        处理自闭合标签。

        参数:
        tag (str): 标签名称。
        attrs (list[tuple[str, str]]): 标签属性列表。

        返回:
        无。
        """
        self.handle_starttag(tag, attrs)


def run_command(command, working_dir=None):
    """
    执行外部命令并打印输出。

    参数:
    command (list[str]): 要执行的命令及参数列表。
    working_dir (str): 命令运行目录。

    返回:
    bool: 执行成功返回 True，否则返回 False。
    """
    print(f"正在执行命令: {' '.join(command)}")

    try:
        result = subprocess.run(
            command,
            check=True,
            text=True,
            capture_output=True,
            encoding="utf-8",
            cwd=working_dir,
        )

        if result.stdout:
            print("\n命令输出 (stdout):")
            print(result.stdout)
        if result.stderr:
            print("\n命令提示 (stderr):")
            print(result.stderr)
        return True
    except FileNotFoundError:
        print(f"错误: 未找到外部命令: {command[0]}")
        return False
    except subprocess.CalledProcessError as error:
        print(f"错误: 命令执行失败，返回代码: {error.returncode}")
        print(f"命令: {' '.join(error.cmd)}")
        if error.stdout:
            print("\n命令输出 (stdout):")
            print(error.stdout)
        if error.stderr:
            print("\n命令错误/警告 (stderr):")
            print(error.stderr)
        return False
    except Exception as error:
        print(f"发生未知错误: {error}")
        return False


def get_resource_path(input_md_file):
    """
    获取 Pandoc 查找图片等资源的目录。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。

    返回:
    str: 输入 Markdown 文件所在目录。
    """
    return os.path.dirname(os.path.abspath(input_md_file))


def get_pandoc_resource_args(input_md_file):
    """
    生成 Pandoc 资源查找参数。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。

    返回:
    list[str]: Pandoc 参数列表。
    """
    return ["--resource-path", "."]


def get_pandoc_input_arg(temp_md_file):
    """
    获取传给 Pandoc 的输入文件参数。

    参数:
    temp_md_file (str): 临时 Markdown 文件路径。

    返回:
    str: 临时 Markdown 文件名。
    """
    return os.path.basename(temp_md_file)


def format_markdown_link_destination(src):
    """
    格式化 Markdown 图片链接地址。

    参数:
    src (str): 图片路径或 URL。

    返回:
    str: 可用于 Markdown 图片语法的链接地址。
    """
    if re.search(r"[\s()<>]", src):
        return f"<{src.replace('>', '%3E')}>"
    return src


def format_typst_string(value):
    """
    格式化 Typst 字符串。

    参数:
    value (str): 原始字符串。

    返回:
    str: Typst 字符串内容。
    """
    return value.replace("\\", "/").replace('"', '\\"')


def escape_typst_content(value):
    """
    转义 Typst 内容文本。

    参数:
    value (str): 原始文本。

    返回:
    str: 转义后的 Typst 内容文本。
    """
    return (
        value.replace("\\", "\\\\")
        .replace("#", "\\#")
        .replace("[", "\\[")
        .replace("]", "\\]")
    )


def extract_zoom_value(style):
    """
    从 Typora img style 中提取 zoom 倍率。

    参数:
    style (str): HTML style 属性。

    返回:
    float: zoom 倍率；未找到则返回 0。
    """
    match = re.search(r"(?:^|;)\s*zoom\s*:\s*([0-9.]+)\s*(%)?", style, re.IGNORECASE)
    if not match:
        return 0

    zoom_value = match.group(1).rstrip(".")
    if not zoom_value:
        return 0

    try:
        numeric_zoom = float(zoom_value)
    except ValueError:
        return 0

    if match.group(2):
        return numeric_zoom / 100
    return numeric_zoom


def get_local_image_size(src, base_dir):
    """
    获取本地图片尺寸。

    参数:
    src (str): 图片路径。
    base_dir (str): Markdown 文件所在目录。

    返回:
    tuple[int, int]: 图片宽度和高度；读取失败时返回 (0, 0)。
    """
    if re.match(r"^[a-z][a-z0-9+.-]*:", src, re.IGNORECASE):
        return 0, 0

    normalized_src = src.replace("/", os.sep)
    image_path = normalized_src
    if not os.path.isabs(image_path):
        image_path = os.path.join(base_dir, image_path)

    image_path = os.path.abspath(image_path)
    if not os.path.exists(image_path):
        return 0, 0

    try:
        with open(image_path, "rb") as image_file:
            header = image_file.read(32)

            if header.startswith(b"\x89PNG\r\n\x1a\n"):
                return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")

            if header.startswith(b"\xff\xd8"):
                image_file.seek(2)
                while True:
                    marker_start = image_file.read(1)
                    if not marker_start:
                        break
                    if marker_start != b"\xff":
                        continue

                    marker = image_file.read(1)
                    while marker == b"\xff":
                        marker = image_file.read(1)
                    if marker in [b"\xd8", b"\xd9"]:
                        continue

                    length_bytes = image_file.read(2)
                    if len(length_bytes) != 2:
                        break
                    segment_length = int.from_bytes(length_bytes, "big")

                    if marker in [
                        b"\xc0",
                        b"\xc1",
                        b"\xc2",
                        b"\xc3",
                        b"\xc5",
                        b"\xc6",
                        b"\xc7",
                        b"\xc9",
                        b"\xca",
                        b"\xcb",
                        b"\xcd",
                        b"\xce",
                        b"\xcf",
                    ]:
                        segment = image_file.read(5)
                        if len(segment) != 5:
                            break
                        return int.from_bytes(segment[3:5], "big"), int.from_bytes(segment[1:3], "big")

                    image_file.seek(segment_length - 2, os.SEEK_CUR)
    except Exception:
        return 0, 0

    return 0, 0


def calculate_image_width(src, style, width_attr, base_dir):
    """
    根据 Typora zoom 和图片尺寸计算 Pandoc 图片宽度。

    参数:
    src (str): 图片路径。
    style (str): HTML style 属性。
    width_attr (str): HTML width 属性。
    base_dir (str): Markdown 文件所在目录。

    返回:
    str: Pandoc 图片 width 属性；无法计算时返回空字符串。
    """
    zoom = extract_zoom_value(style)
    image_width, _ = get_local_image_size(src, base_dir)

    if zoom > 0 and image_width > 0:
        width_percent = image_width * zoom / TARGET_CONTENT_WIDTH_PX * 100
        width_percent = min(max(width_percent, 15), 100)
        return f"{width_percent:g}%"

    if zoom > 0:
        width_percent = zoom * 100
        if width_percent < 30:
            width_percent *= 3
        width_percent = min(max(width_percent, 15), 100)
        return f"{width_percent:g}%"

    return width_attr.strip()


def count_table_columns(table_text):
    """
    统计 Markdown 表格的列数。

    参数:
    table_text (str): Markdown 表格文本。

    返回:
    int: 表格列数。
    """
    lines = table_text.strip().split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('|') and '|' in line[1:]:
            cells = [c.strip() for c in line.split('|')[1:-1] if c.strip()]
            if cells and not all(c.startswith(':') and c.endswith(':') for c in cells if c):
                return len(cells)
    return 0


def estimate_table_width(table_text):
    """
    估算 Markdown 表格的总内容宽度。
    中文字符算 2 个宽度单位，其他字符算 1 个宽度单位。
    返回所有列最大宽度之和。

    参数:
    table_text (str): Markdown 表格文本。

    返回:
    int: 估算的总宽度单位数。
    """
    lines = table_text.strip().split('\n')
    col_max_widths = []
    for line in lines:
        line = line.strip()
        if not line.startswith('|'):
            continue
        # 跳过分隔行 (|---|---|)
        stripped = line.replace('|', '').replace('-', '').replace(':', '').strip()
        if not stripped:
            continue
        cells = [c.strip() for c in line.split('|')[1:-1]]
        for idx, cell in enumerate(cells):
            width = 0
            for ch in cell:
                if '一' <= ch <= '鿿' or '　' <= ch <= '〿' or '＀' <= ch <= '￯':
                    width += 2
                else:
                    width += 1
            if idx >= len(col_max_widths):
                col_max_widths.append(width)
            else:
                col_max_widths[idx] = max(col_max_widths[idx], width)
    return sum(col_max_widths) if col_max_widths else 0


def wrap_wide_tables_for_landscape(markdown_content, width_threshold=70):
    """
    检测宽表格并在前后插入 Typst 代码切换到横向页面。
    根据表格内容总宽度判断是否需要横向，而非固定列数。
    同时将表格前的 <center> 标题也包含在横向页面内。

    参数:
    markdown_content (str): Markdown 内容。
    width_threshold (int): 触发横向的宽度阈值（中文字符算2，其他算1）。

    返回:
    str: 处理后的 Markdown 内容。
    """
    lines = markdown_content.split('\n')
    result_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # 检测表格开始（连续的 | 开头的行）
        if line.strip().startswith('|') and '|' in line.strip()[1:]:
            table_lines = [line]
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith('|'):
                table_lines.append(lines[j])
                j += 1

            table_text = '\n'.join(table_lines)
            table_width = estimate_table_width(table_text)

            if table_width >= width_threshold:
                # 检查前面是否有 <center> 标题需要一起放入横向页面
                caption_lines = []
                check_idx = len(result_lines) - 1
                # 跳过空行，向上寻找 <center>...</center> 标题块
                while check_idx >= 0 and check_idx >= len(result_lines) - 10:
                    prev_line = result_lines[check_idx].strip()
                    if prev_line.lower() == '</center>':
                        # 找到 </center>，继续向上找到 <center>
                        caption_lines.insert(0, result_lines.pop(check_idx))
                        check_idx -= 1
                        while check_idx >= 0:
                            prev = result_lines[check_idx].strip()
                            caption_lines.insert(0, result_lines.pop(check_idx))
                            if prev.lower() == '<center>':
                                break
                            check_idx -= 1
                        break
                    elif prev_line == '':
                        # 跳过空行继续向上搜索
                        check_idx -= 1
                        continue
                    else:
                        # 遇到非空非</center>行，停止搜索
                        break
                    check_idx -= 1

                result_lines.append('```{=typst}')
                result_lines.append('#set page(flipped: true, margin: (x: 1.5cm))')
                result_lines.append('#set text(size: 10.5pt)')
                result_lines.append('#set align(center)')
                result_lines.append('```')
                if caption_lines:
                    result_lines.extend(caption_lines)
                    result_lines.append('')
                result_lines.extend(table_lines)
                result_lines.append('```{=typst}')
                result_lines.append('#set page(flipped: false, margin: (left: 3.175cm, right: 3.175cm))')
                result_lines.append('#set text(size: 12pt)')
                result_lines.append('#set align(start)')
                result_lines.append('```')
            else:
                result_lines.extend(table_lines)

            i = j
        else:
            result_lines.append(line)
            i += 1

    return '\n'.join(result_lines)


def convert_center_tag_to_typst(match):
    """
    将 HTML center 标签转换为 Typst 居中块。

    参数:
    match (re.Match): center 标签匹配结果。

    返回:
    str: Typst 原生居中块。
    """
    center_text = re.sub(r"\s+", " ", match.group(1)).strip()
    if not center_text:
        return ""
    return f'\n```{{=typst}}\n#align(center)[{escape_typst_content(center_text)}]\n```\n'


def convert_img_tag_to_markdown(match, base_dir, output_format):
    """
    将 Typora 生成的 img 标签转换为 Pandoc Markdown 图片语法。

    参数:
    match (re.Match): img 标签匹配结果。
    base_dir (str): Markdown 文件所在目录。
    output_format (str): 输出格式。

    返回:
    str: Markdown 图片语法；无法解析时返回原标签。
    """
    img_tag = match.group(0)
    parser = ImgTagParser()

    try:
        parser.feed(img_tag)
    except Exception:
        return img_tag

    src = parser.attrs.get("src", "").strip()
    if not src:
        return img_tag

    width = calculate_image_width(
        src,
        parser.attrs.get("style", ""),
        parser.attrs.get("width", ""),
        base_dir,
    )

    if output_format == "pdf":
        width_arg = f", width: {width}" if width else ""
        typst_src = format_typst_string(src)
        return f'\n```{{=typst}}\n#align(center)[#image("{typst_src}"{width_arg})]\n```\n'

    markdown_image = f"![]({format_markdown_link_destination(src)})"
    if width:
        markdown_image = f"{markdown_image}{{width={width}}}"
    return markdown_image


def create_preprocessed_markdown(input_md_file, output_file, output_format):
    """
    生成转换专用的临时 Markdown 文件。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_file (str): 输出文件路径，用于生成临时文件名。
    output_format (str): 输出格式。

    返回:
    str: 临时 Markdown 文件路径；失败时返回空字符串。
    """
    temp_base_name = os.path.basename(output_file).replace(" ", "_")
    temp_md_name = f".{temp_base_name}_pandoc_input.md"
    temp_md_path = os.path.join(os.path.dirname(os.path.abspath(output_file)), temp_md_name)

    try:
        with open(input_md_file, "r", encoding="utf-8") as input_file:
            markdown_content = input_file.read()

        base_dir = get_resource_path(input_md_file)
        normalized_format = output_format.lower()
        converted_content = re.sub(
            r"<img\b[^>]*>",
            lambda match: convert_img_tag_to_markdown(match, base_dir, normalized_format),
            markdown_content,
            flags=re.IGNORECASE,
        )

        if normalized_format == "pdf":
            converted_content = wrap_wide_tables_for_landscape(converted_content)
            converted_content = re.sub(
                r"<center>\s*(.*?)\s*</center>",
                convert_center_tag_to_typst,
                converted_content,
                flags=re.IGNORECASE | re.DOTALL,
            )

        with open(temp_md_path, "w", encoding="utf-8") as temp_md_file:
            temp_md_file.write(converted_content)

        return temp_md_path
    except Exception as error:
        print(f"错误: 生成临时 Markdown 文件失败: {error}")
        return ""


def get_temp_typ_path(output_pdf_file):
    """
    获取 PDF 转换使用的临时 Typst 文件路径。

    参数:
    output_pdf_file (str): PDF 输出文件路径。

    返回:
    str: 临时 Typst 文件路径。
    """
    temp_base_name = os.path.basename(output_pdf_file).replace(" ", "_")
    temp_typ_name = f".{temp_base_name}_pandoc_output.typ"
    return os.path.join(os.path.dirname(os.path.abspath(output_pdf_file)), temp_typ_name)


def postprocess_typst_for_landscape_tables(typst_content):
    """
    后处理 Typst 内容，将 #set page(flipped: true) 区域内的 #figure(..., kind: table)
    替换为可跨页的裸 table，以解决表格溢出和重叠问题。

    参数:
    typst_content (str): Pandoc 生成的 Typst 内容。

    返回:
    str: 处理后的 Typst 内容。
    """
    lines = typst_content.split('\n')
    result_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # 检测横向页面设置
        if 'set page(flipped: true' in line:
            result_lines.append(line)
            i += 1

            # 收集到下一个 #set page 之间的所有行
            block_lines = []
            while i < len(lines) and 'set page(' not in lines[i]:
                block_lines.append(lines[i])
                i += 1

            # 在 block_lines 中查找 #figure( 并替换
            new_block = []
            j = 0
            while j < len(block_lines):
                bline = block_lines[j]

                if bline.strip().startswith('#figure('):
                    # 收集整个 figure 块直到匹配的 )
                    figure_lines = [bline]
                    depth = bline.count('(') - bline.count(')')
                    j += 1
                    while j < len(block_lines) and depth > 0:
                        figure_lines.append(block_lines[j])
                        depth += block_lines[j].count('(') - block_lines[j].count(')')
                        j += 1

                    figure_text = '\n'.join(figure_lines)

                    if 'kind: table' in figure_text:
                        # 找到 align(center)[#table( ... )]
                        # 从 #figure( 后面的内容中提取
                        inner_start = figure_text.find('align(center)[')
                        if inner_start >= 0:
                            # 找到 #table( 的开始
                            table_start = figure_text.find('#table(', inner_start)
                            if table_start >= 0:
                                # 从 #table( 开始到 kind: table 之前
                                kind_pos = figure_text.find(', kind: table', table_start)
                                if kind_pos >= 0:
                                    table_text = figure_text[table_start:kind_pos].rstrip()
                                    # 移除末尾的 )] (来自 align(center)[...] 的闭合)
                                    while table_text.endswith(')]') or table_text.endswith(')'):
                                        if table_text.endswith(')]'):
                                            table_text = table_text[:-2]
                                        elif table_text.endswith(')'):
                                            table_text = table_text[:-1]
                                        else:
                                            break
                                    # 确保 table 的括号匹配
                                    open_c = table_text.count('(')
                                    close_c = table_text.count(')')
                                    if close_c < open_c:
                                        table_text += ')' * (open_c - close_c)
                                    # 将固定百分比列宽替换为 auto，按内容自适应
                                    def _replace_cols(m):
                                        inner = m.group(0)
                                        n = inner.count(',') + 1
                                        return 'columns: (' + ', '.join(['auto'] * n) + ',)'
                                    table_text = re.sub(
                                        r'columns:\s*\([^)]+\)',
                                        _replace_cols,
                                        table_text,
                                    )
                                    new_block.append(table_text)
                                    continue

                    # 无法提取，保留原内容
                    new_block.extend(figure_lines)

                elif bline.strip().startswith('#table('):
                    # 裸 table 块（已去掉 figure 包装），将固定列宽替换为 auto
                    table_lines = [bline]
                    depth = bline.count('(') - bline.count(')')
                    j += 1
                    while j < len(block_lines) and depth > 0:
                        table_lines.append(block_lines[j])
                        depth += block_lines[j].count('(') - block_lines[j].count(')')
                        j += 1
                    table_text = '\n'.join(table_lines)

                    def _replace_cols_bare(m):
                        inner = m.group(0)
                        n = inner.count(',') + 1
                        return 'columns: (' + ', '.join(['auto'] * n) + ',)'
                    table_text = re.sub(
                        r'columns:\s*\([^)]+\)',
                        _replace_cols_bare,
                        table_text,
                    )
                    new_block.append(table_text)
                else:
                    new_block.append(bline)
                    j += 1

            result_lines.extend(new_block)
        else:
            result_lines.append(line)
            i += 1

    return '\n'.join(result_lines)


def remove_temp_file(file_path, file_label):
    """
    删除临时文件。

    参数:
    file_path (str): 临时文件路径。
    file_label (str): 临时文件说明。

    返回:
    bool: 删除成功或文件不存在返回 True，否则返回 False。
    """
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as error:
            print(f"警告: 无法删除{file_label} {file_path}: {error}")
            return False
    return True


def get_output_path(input_md_file, output_format):
    """
    根据输入文件路径生成输出文件路径。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_format (str): 输出格式。

    返回:
    str: 输出文件路径。
    """
    input_dir = os.path.dirname(os.path.abspath(input_md_file))
    return os.path.join(input_dir, f"output.{output_format}")


def validate_common_input(input_md_file):
    """
    检查输入文件是否存在。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。

    返回:
    bool: 检查通过返回 True，否则返回 False。
    """
    if not os.path.exists(input_md_file):
        print(f"错误: 输入 Markdown 文件不存在: {input_md_file}")
        return False
    if not PANDOC_EXE:
        print("错误: 未找到 pandoc。")
        print("请将 pandoc.exe 放在程序目录、tools 子目录，或确保 D:\\Pandoc\\pandoc.exe 可用。")
        return False
    return True


def convert_markdown_to_word(input_md_file, output_docx_file, reference_doc_template):
    """
    将 Markdown 文件转换为 DOCX 文件。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_docx_file (str): 输出 DOCX 文件路径。
    reference_doc_template (str): Word 模板文件路径。

    返回:
    bool: 转换成功返回 True，否则返回 False。
    """
    if not validate_common_input(input_md_file):
        return False
    if not reference_doc_template:
        print("错误: 未找到 Word 模板 template.docx。")
        return False

    temp_md_file = create_preprocessed_markdown(input_md_file, output_docx_file, "docx")
    if not temp_md_file:
        return False

    try:
        command = [
            PANDOC_EXE,
            "--reference-doc",
            reference_doc_template,
            *get_pandoc_resource_args(input_md_file),
            "-s",
            get_pandoc_input_arg(temp_md_file),
            "-o",
            output_docx_file,
        ]

        if not run_command(command, get_resource_path(input_md_file)):
            return False
    finally:
        remove_temp_file(temp_md_file, "临时 Markdown 文件")

    print("\n转换成功！")
    print(f"输入文件: {input_md_file}")
    print(f"输出文件: {output_docx_file}")
    print(f"使用模板: {reference_doc_template}")
    return True


def convert_markdown_to_html(input_md_file, output_html_file, css_template, header_template):
    """
    将 Markdown 文件转换为 HTML 文件。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_html_file (str): 输出 HTML 文件路径。
    css_template (str): HTML CSS 模板路径。
    header_template (str): HTML 页眉模板路径。

    返回:
    bool: 转换成功返回 True，否则返回 False。
    """
    if not validate_common_input(input_md_file):
        return False
    if not css_template:
        print("错误: 未找到 HTML 样式模板 template.html.css。")
        return False
    if not header_template:
        print("错误: 未找到 HTML 页眉模板 template.html.header。")
        return False

    inline_header_template = create_inline_html_header(css_template, output_html_file)
    if not inline_header_template:
        return False
    temp_md_file = create_preprocessed_markdown(input_md_file, output_html_file, "html")
    if not temp_md_file:
        remove_temp_file(inline_header_template, "临时样式文件")
        return False

    try:
        command = [
            PANDOC_EXE,
            "--standalone",
            "--embed-resources",
            "--toc",
            "--mathml",
            *get_pandoc_resource_args(input_md_file),
            "--include-in-header",
            inline_header_template,
            "--include-before-body",
            header_template,
            get_pandoc_input_arg(temp_md_file),
            "-o",
            output_html_file,
        ]

        if not run_command(command, get_resource_path(input_md_file)):
            return False
    finally:
        remove_temp_file(inline_header_template, "临时样式文件")
        remove_temp_file(temp_md_file, "临时 Markdown 文件")

    print("\n转换成功！")
    print(f"输入文件: {input_md_file}")
    print(f"输出文件: {output_html_file}")
    print("使用 CSS 模板: 已内联到 HTML")
    print(f"使用页眉模板: {header_template}")
    return True


def convert_markdown_to_pdf(input_md_file, output_pdf_file, typst_template):
    """
    将 Markdown 文件转换为 PDF 文件。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_pdf_file (str): 输出 PDF 文件路径。
    typst_template (str): Typst 模板文件路径。

    返回:
    bool: 转换成功返回 True，否则返回 False。
    """
    if not validate_common_input(input_md_file):
        return False
    if not typst_template:
        print("错误: 未找到 Typst 模板 template.typ。")
        return False
    if not TYPST_EXE:
        print("错误: 未找到 typst。")
        print("请将 typst.exe 放在程序目录、tools 子目录，或确保 D:\\typst\\typst.exe 可用。")
        return False

    temp_md_file = create_preprocessed_markdown(input_md_file, output_pdf_file, "pdf")
    if not temp_md_file:
        return False

    try:
        temp_typ_file = get_temp_typ_path(output_pdf_file)
        pandoc_command = [
            PANDOC_EXE,
            "--standalone",
            "--to",
            "typst",
            "--template",
            typst_template,
            *get_pandoc_resource_args(input_md_file),
            get_pandoc_input_arg(temp_md_file),
            "-o",
            os.path.basename(temp_typ_file),
        ]

        if not run_command(pandoc_command, get_resource_path(input_md_file)):
            return False

        # 后处理 Typst 文件：将横向页面中的 figure 表格转为可跨页的裸 table
        try:
            with open(temp_typ_file, "r", encoding="utf-8") as f:
                typst_content = f.read()
            typst_content = postprocess_typst_for_landscape_tables(typst_content)
            with open(temp_typ_file, "w", encoding="utf-8") as f:
                f.write(typst_content)
        except Exception as e:
            print(f"警告: Typst 后处理失败: {e}")

        typst_command = [
            TYPST_EXE,
            "compile",
            os.path.basename(temp_typ_file),
            output_pdf_file,
        ]

        if not run_command(typst_command, get_resource_path(input_md_file)):
            return False
    finally:
        remove_temp_file(temp_md_file, "临时 Markdown 文件")
        remove_temp_file(temp_typ_file, "临时 Typst 文件")

    print("\n转换成功！")
    print(f"输入文件: {input_md_file}")
    print(f"输出文件: {output_pdf_file}")
    print(f"使用 Typst 模板: {typst_template}")
    return True


def convert_by_format(input_md_file, output_format):
    """
    根据指定格式执行转换。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。
    output_format (str): 输出格式，支持 docx、pdf、html。

    返回:
    bool: 转换成功返回 True，否则返回 False。
    """
    normalized_format = output_format.lower()

    if normalized_format == "docx":
        return convert_markdown_to_word(
            input_md_file,
            get_output_path(input_md_file, "docx"),
            REFERENCE_TEMPLATE,
        )
    if normalized_format == "pdf":
        return convert_markdown_to_pdf(
            input_md_file,
            get_output_path(input_md_file, "pdf"),
            TYPST_TEMPLATE,
        )
    if normalized_format == "html":
        return convert_markdown_to_html(
            input_md_file,
            get_output_path(input_md_file, "html"),
            HTML_CSS_TEMPLATE,
            HTML_HEADER_TEMPLATE,
        )

    print(f"错误: 不支持的输出格式: {output_format}")
    print("支持的格式: docx, pdf, html")
    return False


def convert_all_formats(input_md_file):
    """
    按顺序转换为全部输出格式。

    参数:
    input_md_file (str): 输入 Markdown 文件路径。

    返回:
    bool: 全部成功返回 True，否则返回 False。
    """
    has_failure = False

    print("\nConverting Word, PDF, and HTML in sequence...")
    for index, output_format in enumerate(["docx", "pdf", "html"], start=1):
        print(f"\n[{index}/3] Converting to {output_format} ...")
        if convert_by_format(input_md_file, output_format):
            print(f"[{output_format}] Completed.")
        else:
            has_failure = True
            print(f"[{output_format}] Failed.")

    print("")
    if has_failure:
        print("Some conversions failed. Check the error output above.")
        return False

    print("All conversions completed.")
    print("Output files should be in the same directory as the input file.")
    return True


def run_interactive_mode():
    """
    以交互菜单模式运行程序。

    参数:
    无。

    返回:
    bool: 操作成功返回 True，否则返回 False。
    """
    print("========================================")
    print("  Markdown to Document Converter")
    print("========================================")
    print("")
    print(f'Input file: "{DEFAULT_INPUT_MD}"')
    print(f'Runner: "{os.path.join(APP_DIR, os.path.basename(sys.executable if getattr(sys, "frozen", False) else __file__))}"')
    print("")
    print("Select output format:")
    print("  1. Word (.docx)")
    print("  2. PDF")
    print("  3. HTML")
    print("  4. All formats (.docx + .pdf + .html)")
    print("  5. Exit")
    print("")

    choice = input("Select [1/2/3/4/5]: ").strip()
    if choice == "5":
        return True

    if choice == "1":
        return convert_by_format(DEFAULT_INPUT_MD, "docx")
    if choice == "2":
        return convert_by_format(DEFAULT_INPUT_MD, "pdf")
    if choice == "3":
        return convert_by_format(DEFAULT_INPUT_MD, "html")
    if choice == "4":
        return convert_all_formats(DEFAULT_INPUT_MD)

    print("错误: 无效的选择，请输入 1 到 5。")
    return False


def pause_if_interactive():
    """
    在交互模式下暂停，避免窗口直接关闭。

    参数:
    无。

    返回:
    bool: 始终返回 True。
    """
    try:
        input("\n按回车键退出...")
    except EOFError:
        pass
    return True


def main():
    """
    解析命令行参数并执行转换。

    参数:
    无。

    返回:
    bool: 执行成功返回 True，否则返回 False。
    """
    if len(sys.argv) == 1:
        result = run_interactive_mode()
        pause_if_interactive()
        return result

    input_md_file = DEFAULT_INPUT_MD
    output_format = "docx"

    if len(sys.argv) >= 2:
        input_md_file = sys.argv[1]
    if len(sys.argv) >= 3:
        output_format = sys.argv[2]

    if output_format.lower() == "all":
        return convert_all_formats(input_md_file)

    return convert_by_format(input_md_file, output_format)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
