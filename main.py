"""
一問一答PDF自動生成プログラム

input/ フォルダ内のCSVファイルを読み込み、
問題PDFと解答PDFを output/problem/ と output/solution/ に出力する。
"""

import csv
import glob
import os
import sys

import yaml
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, B5, letter
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import ParagraphStyle


def load_config(config_path="config.yaml"):
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_page_size(config):
    sizes = {"A4": A4, "B5": B5, "Letter": letter, "letter": letter}
    size = sizes.get(config["page"]["size"], A4)
    if config["page"]["orientation"] == "landscape":
        size = (size[1], size[0])
    return size


def find_font(config):
    font_dir = config["font"]["directory"]
    specified = config["font"].get("file", "")

    if specified:
        path = os.path.join(font_dir, specified)
        if os.path.exists(path):
            return path
        print(f"[ERROR] 指定されたフォントが見つかりません: {path}")
        sys.exit(1)

    # 自動検出
    for ext in ("*.ttf", "*.otf", "*.TTF", "*.OTF"):
        files = glob.glob(os.path.join(font_dir, ext))
        if files:
            return files[0]

    print(f"[ERROR] {font_dir}/ にフォントファイル(.ttf/.otf)が見つかりません。")
    print("フォントファイルを font/ ディレクトリに配置してください。")
    sys.exit(1)


def register_font(font_path):
    font_name = "CustomFont"
    pdfmetrics.registerFont(TTFont(font_name, font_path))
    return font_name


def load_csv(filepath, config):
    encoding = config["csv"]["encoding"]
    delimiter = config["csv"]["delimiter"]
    has_header = config["csv"]["has_header"]

    items = []
    with open(filepath, "r", encoding=encoding) as f:
        reader = csv.reader(f, delimiter=delimiter)
        for i, row in enumerate(reader):
            if i == 0 and has_header:
                continue
            if len(row) >= 2:
                term = row[0].strip()
                desc = row[1].strip()
                if term or desc:
                    items.append((term, desc))
    return items


def draw_header(c, page_width, margin_top, title_text, font_name, font_size):
    c.setFont(font_name, font_size)
    c.drawCentredString(page_width / 2, margin_top, title_text)


def draw_page_number(c, page_width, margin_bottom, page_num, fmt, font_name):
    c.setFont(font_name, 9)
    text = fmt.replace("{n}", str(page_num))
    c.drawCentredString(page_width / 2, margin_bottom - 10 * mm, text)


def wrap_text(text, font_name, font_size, max_width):
    """テキストを指定幅で折り返す。"""
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        current = ""
        for char in paragraph:
            test = current + char
            w = pdfmetrics.stringWidth(test, font_name, font_size)
            if w > max_width:
                lines.append(current)
                current = char
            else:
                current = test
        if current:
            lines.append(current)
    return lines


def generate_pdf(filepath, items, config, font_name, mode):
    """
    mode: "problem" または "solution"
    表形式で左に説明文、右に解答欄（問題）または用語（解答）を配置する。
    """
    cfg_page = config["page"]
    cfg_title = config["title"]
    cfg_num = config["numbering"]
    cfg_pn = config["page_number"]
    cfg_body = config["body"]
    cfg_table = config.get("table", {})

    page_size = get_page_size(config)
    margins = cfg_page["margin"]

    # タイトル文字列の組み立て
    base = cfg_title["text"] if cfg_title["text"] else ""
    suffix = cfg_title["problem_suffix"] if mode == "problem" else cfg_title["solution_suffix"]
    title_text = (base + " " + suffix).strip() if base else suffix.strip()

    # スタイル定義
    font_size = cfg_body["desc_font_size"]
    desc_style = ParagraphStyle(
        "desc", fontName=font_name, fontSize=font_size,
        leading=font_size * cfg_body["line_height"],
        wordWrap="CJK",
        alignment=0,  # 左揃え
    )
    answer_style = ParagraphStyle(
        "answer", fontName=font_name, fontSize=cfg_body["term_font_size"],
        leading=cfg_body["term_font_size"] * cfg_body["line_height"],
        wordWrap="CJK",
        alignment=0,  # 左揃え
    )
    title_style = ParagraphStyle(
        "title", fontName=font_name, fontSize=cfg_title["font_size"],
        alignment=1, spaceAfter=6 * mm,
    )
    num_style = ParagraphStyle(
        "num", fontName=font_name, fontSize=font_size,
        leading=font_size * cfg_body["line_height"],
        alignment=1,
    )

    # 列幅の比率
    answer_ratio = cfg_table.get("answer_col_ratio", 0.3)

    # ページ番号の描画用コールバック
    page_num_show = cfg_pn["show"]
    page_num_fmt = cfg_pn["format"]

    title_font_size = cfg_title["font_size"]
    title_area_height = title_font_size + 6 * mm

    def on_page(canvas_obj, doc):
        if cfg_title["show"]:
            canvas_obj.setFont(font_name, title_font_size)
            title_y = page_size[1] - margins["top"] * mm - title_font_size
            canvas_obj.drawCentredString(
                page_size[0] / 2,
                title_y,
                title_text,
            )
        if page_num_show:
            canvas_obj.setFont(font_name, 9)
            pn_text = page_num_fmt.replace("{n}", str(doc.page))
            canvas_obj.drawCentredString(
                page_size[0] / 2, margins["bottom"] * mm - 10 * mm, pn_text
            )

    doc = SimpleDocTemplate(
        filepath, pagesize=page_size,
        topMargin=margins["top"] * mm + (title_area_height if cfg_title["show"] else 0),
        bottomMargin=margins["bottom"] * mm,
        leftMargin=margins["left"] * mm,
        rightMargin=margins["right"] * mm,
    )

    content_width = page_size[0] - margins["left"] * mm - margins["right"] * mm
    num_col_width = cfg_table.get("num_col_width", 10) * mm
    answer_col_width = content_width * answer_ratio
    desc_col_width = content_width - answer_col_width - num_col_width
    row_min_height = cfg_table.get("row_min_height", 15) * mm

    # テーブルデータ構築
    num_format = cfg_num["format"]
    start_num = cfg_num["start"]
    show_num = cfg_num["show"]

    table_data = []
    for idx, (term, desc) in enumerate(items):
        number = start_num + idx
        num_cell = Paragraph(
            num_format.replace("{n}", str(number)), num_style
        ) if show_num else ""

        desc_cell = Paragraph(desc, desc_style)

        if mode == "problem":
            answer_cell = Paragraph("", answer_style)
        else:
            answer_cell = Paragraph(term, answer_style)

        table_data.append([num_cell, desc_cell, answer_cell])

    table = Table(
        table_data,
        colWidths=[num_col_width, desc_col_width, answer_col_width],
        repeatRows=0,
    )

    # テーブルスタイル
    style_cmds = [
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
    ]

    # 行の最小高さを設定
    for i in range(len(table_data)):
        style_cmds.append(("MINROWHEIGHT", (0, i), (-1, i), row_min_height))

    table.setStyle(TableStyle(style_cmds))

    elements = [table]
    doc.build(elements, onFirstPage=on_page, onLaterPages=on_page)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="一問一答PDF自動生成")
    parser.add_argument(
        "files", nargs="*",
        help="処理するCSVファイル名（拡張子なしでも可）。未指定の場合はinput/内の全CSVを処理",
    )
    args = parser.parse_args()

    config = load_config()

    # フォント登録
    font_path = find_font(config)
    font_name = register_font(font_path)
    print(f"[INFO] フォント: {font_path}")

    # ディレクトリ作成
    os.makedirs(config["output"]["problem_dir"], exist_ok=True)
    os.makedirs(config["output"]["solution_dir"], exist_ok=True)

    # CSVファイルの一覧を決定
    if args.files:
        csv_files = []
        for name in args.files:
            # 拡張子なしの場合は .csv を付与し、input/ を前置
            if not name.endswith(".csv"):
                name = name + ".csv"
            if not os.path.sep in name and not name.startswith("input"):
                name = os.path.join("input", name)
            if os.path.exists(name):
                csv_files.append(name)
            else:
                print(f"[WARN] ファイルが見つかりません: {name}")
    else:
        csv_files = glob.glob(os.path.join("input", "*.csv"))

    if not csv_files:
        print("[WARN] 処理対象のCSVファイルがありません。")
        return

    for csv_path in csv_files:
        basename = os.path.splitext(os.path.basename(csv_path))[0]
        items = load_csv(csv_path, config)

        if not items:
            print(f"[WARN] {csv_path}: 有効なデータがありません。スキップします。")
            continue

        # タイトルが未設定の場合、CSVファイル名を使用
        original_title = config["title"]["text"]
        if not config["title"]["text"]:
            config["title"]["text"] = basename

        problem_path = os.path.join(config["output"]["problem_dir"], f"{basename}.pdf")
        solution_path = os.path.join(config["output"]["solution_dir"], f"{basename}.pdf")

        generate_pdf(problem_path, items, config, font_name, "problem")
        generate_pdf(solution_path, items, config, font_name, "solution")

        # タイトルを元に戻す
        config["title"]["text"] = original_title

        print(f"[OK] {csv_path} -> {problem_path}, {solution_path} ({len(items)}問)")

    print("[INFO] 完了しました。")


if __name__ == "__main__":
    main()
