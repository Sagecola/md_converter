import os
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


def run_command(command):
    """
    执行外部命令并打印输出。

    参数:
    command (list[str]): 要执行的命令及参数列表。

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

    command = [
        PANDOC_EXE,
        "--reference-doc",
        reference_doc_template,
        "-s",
        input_md_file,
        "-o",
        output_docx_file,
    ]

    if not run_command(command):
        return False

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

    try:
        command = [
            PANDOC_EXE,
            "--standalone",
            "--toc",
            "--mathjax",
            "--include-in-header",
            inline_header_template,
            "--include-before-body",
            header_template,
            input_md_file,
            "-o",
            output_html_file,
        ]

        if not run_command(command):
            return False
    finally:
        if os.path.exists(inline_header_template):
            try:
                os.remove(inline_header_template)
            except Exception as error:
                print(f"警告: 无法删除临时样式文件 {inline_header_template}: {error}")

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

    command = [
        PANDOC_EXE,
        "--standalone",
        "--pdf-engine",
        TYPST_EXE,
        "--template",
        typst_template,
        input_md_file,
        "-o",
        output_pdf_file,
    ]

    if not run_command(command):
        return False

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
