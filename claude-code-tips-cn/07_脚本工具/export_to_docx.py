from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable

import mistune
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_NAME = "claude-code-tips-cn"
ROOT_DIR = Path(__file__).resolve().parents[1]
INPUT_DIRS = [
    ROOT_DIR / "03_中文整理稿",
    ROOT_DIR / "04_发布版教程",
]
SINGLE_OUTPUT_DIR = ROOT_DIR / "05_word导出" / "单篇Word"
MERGED_OUTPUT_DIR = ROOT_DIR / "05_word导出" / "合集Word"
LOG_PATH = ROOT_DIR / "05_word导出" / "导出日志.md"
MARKDOWN = mistune.create_markdown(renderer="ast")
GENERATED_AT = datetime.now()
DATE_TEXT = GENERATED_AT.strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class ExportRecord:
    source: Path
    output: Path | None
    success: bool
    message: str = ""


@dataclass
class ExportStats:
    single_records: list[ExportRecord] = field(default_factory=list)
    merged_records: list[ExportRecord] = field(default_factory=list)

    @property
    def total_success(self) -> int:
        return sum(1 for item in self.single_records + self.merged_records if item.success)

    @property
    def total_failure(self) -> int:
        return sum(1 for item in self.single_records + self.merged_records if not item.success)


def ensure_dirs() -> None:
    SINGLE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MERGED_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def markdown_files(directory: Path) -> list[Path]:
    return sorted([item for item in directory.iterdir() if item.suffix.lower() == ".md"])


def extract_title(markdown_text: str, fallback: str) -> str:
    for line in markdown_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback


def safe_filename(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", name).strip()
    return cleaned or "未命名文档"


def add_cover_page(document: Document, title: str) -> None:
    p = document.add_paragraph()
    p.alignment = 1
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(24)

    p = document.add_paragraph()
    p.alignment = 1
    run = p.add_run(PROJECT_NAME)
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(90, 90, 90)

    p = document.add_paragraph()
    p.alignment = 1
    run = p.add_run(f"生成日期：{DATE_TEXT}")
    run.font.size = Pt(12)

    document.add_page_break()


def add_toc_page(document: Document) -> None:
    title = document.add_paragraph()
    title.style = "Heading 1"
    title.add_run("目录")

    note = document.add_paragraph()
    note.add_run("提示：如目录未自动刷新，请在 Word 中全选后按 F9 更新。")

    paragraph = document.add_paragraph()
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'

    fld_separate = OxmlElement("w:fldChar")
    fld_separate.set(qn("w:fldCharType"), "separate")

    text = OxmlElement("w:t")
    text.text = "目录将在 Word 中打开后显示。"

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_separate)
    run._r.append(text)
    run._r.append(fld_end)
    document.add_page_break()


def configure_document(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "微软雅黑"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    normal.font.size = Pt(11)

    for level in range(1, 4):
        style = styles[f"Heading {level}"]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    if "Markdown Code" not in styles:
        code_style = styles.add_style("Markdown Code", WD_STYLE_TYPE.PARAGRAPH)
        code_style.base_style = styles["Normal"]
        code_style.font.name = "Consolas"
        code_style._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        code_style.font.size = Pt(10)
        code_style.paragraph_format.left_indent = Inches(0.2)
        code_style.paragraph_format.space_before = Pt(4)
        code_style.paragraph_format.space_after = Pt(4)

    if "Markdown Quote" not in styles:
        quote_style = styles.add_style("Markdown Quote", WD_STYLE_TYPE.PARAGRAPH)
        quote_style.base_style = styles["Normal"]
        quote_style.font.italic = True
        quote_style.font.color.rgb = RGBColor(80, 80, 80)
        quote_style.paragraph_format.left_indent = Inches(0.3)
        quote_style.paragraph_format.space_before = Pt(2)
        quote_style.paragraph_format.space_after = Pt(2)


def shade_paragraph(paragraph, fill: str = "F3F3F3") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def render_inlines(paragraph, nodes: Iterable[dict], bold: bool = False, italic: bool = False) -> None:
    for node in nodes:
        node_type = node["type"]
        if node_type == "text":
            run = paragraph.add_run(node.get("raw", ""))
            run.bold = bold
            run.italic = italic
        elif node_type == "strong":
            render_inlines(paragraph, node.get("children", []), bold=True or bold, italic=italic)
        elif node_type == "emphasis":
            render_inlines(paragraph, node.get("children", []), bold=bold, italic=True or italic)
        elif node_type == "codespan":
            run = paragraph.add_run(node.get("raw", ""))
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.bold = bold
            run.italic = italic
        elif node_type == "link":
            render_inlines(paragraph, node.get("children", []), bold=bold, italic=italic)
            url = node.get("attrs", {}).get("url")
            if url:
                tail = paragraph.add_run(f" ({url})")
                tail.font.color.rgb = RGBColor(5, 99, 193)
        elif node_type == "linebreak":
            paragraph.add_run().add_break()
        elif node_type == "softbreak":
            paragraph.add_run("\n")
        elif node_type == "image":
            alt = node.get("attrs", {}).get("alt") or "图片"
            url = node.get("attrs", {}).get("url", "")
            paragraph.add_run(f"[图片: {alt}] {url}")
        else:
            render_inlines(paragraph, node.get("children", []), bold=bold, italic=italic)


def render_blocks(document: Document, nodes: Iterable[dict], list_depth: int = 0) -> None:
    for node in nodes:
        node_type = node["type"]
        if node_type == "blank_line":
            continue
        if node_type == "heading":
            level = min(max(int(node.get("attrs", {}).get("level", 1)), 1), 9)
            paragraph = document.add_paragraph(style=f"Heading {min(level, 3)}")
            render_inlines(paragraph, node.get("children", []))
        elif node_type == "paragraph":
            paragraph = document.add_paragraph()
            render_inlines(paragraph, node.get("children", []))
        elif node_type == "block_text":
            paragraph = document.add_paragraph()
            render_inlines(paragraph, node.get("children", []))
        elif node_type == "list":
            render_list(document, node, list_depth)
        elif node_type == "block_quote":
            for child in node.get("children", []):
                if child["type"] == "paragraph":
                    paragraph = document.add_paragraph(style="Markdown Quote")
                    render_inlines(paragraph, child.get("children", []))
                else:
                    render_blocks(document, [child], list_depth)
        elif node_type == "block_code":
            info = node.get("attrs", {}).get("info", "").strip()
            if info:
                label = document.add_paragraph(style="Markdown Code")
                label.add_run(info)
                shade_paragraph(label, "EAEAEA")
            paragraph = document.add_paragraph(style="Markdown Code")
            paragraph.add_run(node.get("raw", "").rstrip("\n"))
            shade_paragraph(paragraph)
        elif node_type == "thematic_break":
            document.add_paragraph("-" * 20)
        elif node_type == "block_html":
            paragraph = document.add_paragraph(style="Markdown Code")
            paragraph.add_run(node.get("raw", ""))
            shade_paragraph(paragraph)
        else:
            render_blocks(document, node.get("children", []), list_depth)


def render_list(document: Document, node: dict, list_depth: int) -> None:
    ordered = bool(node.get("attrs", {}).get("ordered"))
    children = node.get("children", [])
    style_names = ["List Number", "List Number 2", "List Number 3"] if ordered else [
        "List Bullet",
        "List Bullet 2",
        "List Bullet 3",
    ]
    style_name = style_names[min(list_depth, len(style_names) - 1)]

    for index, item in enumerate(children, start=1):
        item_children = item.get("children", [])
        first_block = True
        for child in item_children:
            if child["type"] in {"block_text", "paragraph"}:
                paragraph = document.add_paragraph(style=style_name)
                render_inlines(paragraph, child.get("children", []))
                if not first_block:
                    paragraph.paragraph_format.left_indent = Inches(0.3 + 0.2 * list_depth)
                first_block = False
            elif child["type"] == "list":
                render_list(document, child, list_depth + 1)
            elif child["type"] == "block_quote":
                render_blocks(document, [child], list_depth + 1)
            elif child["type"] == "block_code":
                paragraph = document.add_paragraph(style="Markdown Code")
                paragraph.add_run(child.get("raw", "").rstrip("\n"))
                paragraph.paragraph_format.left_indent = Inches(0.5 + 0.2 * list_depth)
                shade_paragraph(paragraph)
            else:
                render_blocks(document, [child], list_depth + 1)


def render_markdown(document: Document, markdown_text: str) -> None:
    ast = MARKDOWN(markdown_text)
    render_blocks(document, ast)


def add_document_body(document: Document, title: str, markdown_text: str, add_cover: bool = True) -> None:
    if add_cover:
        add_cover_page(document, title)
        add_toc_page(document)
    render_markdown(document, markdown_text)


def export_single(markdown_path: Path) -> ExportRecord:
    try:
        markdown_text = markdown_path.read_text(encoding="utf-8")
        title = extract_title(markdown_text, markdown_path.stem)
        output_path = SINGLE_OUTPUT_DIR / f"{safe_filename(title)}.docx"

        document = Document()
        configure_document(document)
        add_document_body(document, title, markdown_text, add_cover=True)
        document.save(output_path)
        return ExportRecord(markdown_path, output_path, True, "导出成功")
    except Exception as exc:  # noqa: BLE001
        return ExportRecord(markdown_path, None, False, str(exc))


def export_merged(source_dir: Path, title: str) -> ExportRecord:
    output_path = MERGED_OUTPUT_DIR / f"{safe_filename(title)}.docx"
    try:
        document = Document()
        configure_document(document)
        add_cover_page(document, title)
        add_toc_page(document)

        files = markdown_files(source_dir)
        for index, markdown_path in enumerate(files):
            markdown_text = markdown_path.read_text(encoding="utf-8")
            doc_title = extract_title(markdown_text, markdown_path.stem)
            heading = document.add_paragraph(style="Heading 1")
            heading.add_run(doc_title)
            render_markdown(document, markdown_text)
            if index != len(files) - 1:
                document.add_page_break()

        document.save(output_path)
        return ExportRecord(source_dir, output_path, True, "合集导出成功")
    except Exception as exc:  # noqa: BLE001
        return ExportRecord(source_dir, None, False, str(exc))


def write_log(stats: ExportStats) -> None:
    lines = [
        "# Word 导出日志",
        "",
        f"- 项目名：`{PROJECT_NAME}`",
        f"- 生成时间：`{DATE_TEXT}`",
        f"- 单篇成功：`{sum(1 for r in stats.single_records if r.success)}`",
        f"- 单篇失败：`{sum(1 for r in stats.single_records if not r.success)}`",
        f"- 合集成功：`{sum(1 for r in stats.merged_records if r.success)}`",
        f"- 合集失败：`{sum(1 for r in stats.merged_records if not r.success)}`",
        "",
        "## 单篇导出结果",
        "",
    ]

    for record in stats.single_records:
        status = "成功" if record.success else "失败"
        lines.append(f"- `{status}` `{record.source.name}`")
        if record.output:
            lines.append(f"  - 输出：`{record.output}`")
        if record.message:
            lines.append(f"  - 说明：{record.message}")

    lines.extend(["", "## 合集导出结果", ""])
    for record in stats.merged_records:
        status = "成功" if record.success else "失败"
        lines.append(f"- `{status}` `{record.source.name}`")
        if record.output:
            lines.append(f"  - 输出：`{record.output}`")
        if record.message:
            lines.append(f"  - 说明：{record.message}")

    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ensure_dirs()
    stats = ExportStats()

    for source_dir in INPUT_DIRS:
        for markdown_path in markdown_files(source_dir):
            stats.single_records.append(export_single(markdown_path))

    stats.merged_records.append(export_merged(INPUT_DIRS[0], "中文整理稿合集"))
    stats.merged_records.append(export_merged(INPUT_DIRS[1], "发布版教程合集"))

    write_log(stats)

    print(f"项目：{PROJECT_NAME}")
    print(f"生成时间：{DATE_TEXT}")
    print(f"单篇导出：{sum(1 for r in stats.single_records if r.success)}/{len(stats.single_records)} 成功")
    print(f"合集导出：{sum(1 for r in stats.merged_records if r.success)}/{len(stats.merged_records)} 成功")
    print(f"总成功：{stats.total_success}")
    print(f"总失败：{stats.total_failure}")
    print(f"日志文件：{LOG_PATH}")

    return 0 if stats.total_failure == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
