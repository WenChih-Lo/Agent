#!/usr/bin/env python3
"""
統計「你要先會什麼」欄位中出現的名詞，依重複率排序。

使用方法：
    python analyze_prerequisites.py <資料檔案路徑>

支援格式：
    - CSV (.csv)
    - Excel (.xlsx, .xls)

若未指定檔案，則從 stdin 讀取 CSV。
"""

import sys
import re
import collections
import argparse

import jieba
import jieba.posseg as pseg
import pandas as pd


COLUMN_NAMES = ["你要先會什麼", "你要先会什么", "prerequisites", "prerequisite"]


def find_column(df: pd.DataFrame) -> str:
    """找出欄位名稱（支援大小寫不敏感比對）。"""
    lower_map = {c.lower(): c for c in df.columns}
    for name in COLUMN_NAMES:
        if name in df.columns:
            return name
        if name.lower() in lower_map:
            return lower_map[name.lower()]
    raise ValueError(
        f"找不到「你要先會什麼」欄位。現有欄位：{list(df.columns)}"
    )


def load_data(path: str) -> pd.DataFrame:
    """從 CSV 或 Excel 載入資料。"""
    if path.endswith((".xlsx", ".xls")):
        return pd.read_excel(path)
    return pd.read_csv(path)


def extract_nouns(text: str) -> list[str]:
    """使用 jieba 詞性標注，擷取名詞（n 開頭的詞性）。"""
    if not isinstance(text, str) or not text.strip():
        return []
    words = pseg.cut(text)
    # 保留名詞（n*）及英文技術詞彙（eng）
    nouns = [
        pair.word.strip()
        for pair in words
        if (pair.flag.startswith("n") or pair.flag == "eng") and len(pair.word.strip()) > 1
    ]
    return nouns


def analyze(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """統計欄位中所有名詞的出現次數，回傳依頻率排序的 DataFrame。"""
    counter: collections.Counter = collections.Counter()
    for text in df[col].dropna():
        nouns = extract_nouns(str(text))
        counter.update(nouns)

    result = pd.DataFrame(
        counter.most_common(), columns=["名詞", "出現次數"]
    )
    total = result["出現次數"].sum()
    result["重複率"] = (result["出現次數"] / total * 100).round(2).astype(str) + "%"
    return result


def main():
    parser = argparse.ArgumentParser(description="統計「你要先會什麼」欄位名詞重複率")
    parser.add_argument(
        "file",
        nargs="?",
        default=None,
        help="CSV 或 Excel 資料檔路徑（不指定則從 stdin 讀取）",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="輸出結果到 CSV 檔案（不指定則印到畫面）",
    )
    parser.add_argument(
        "-n", "--top",
        type=int,
        default=None,
        help="只顯示前 N 個名詞",
    )
    args = parser.parse_args()

    if args.file:
        df = load_data(args.file)
    else:
        df = pd.read_csv(sys.stdin)

    col = find_column(df)
    print(f"使用欄位：「{col}」，共 {len(df)} 筆資料\n")

    result = analyze(df, col)

    if args.top:
        result = result.head(args.top)

    if args.output:
        result.to_csv(args.output, index=False, encoding="utf-8-sig")
        print(f"結果已儲存至 {args.output}")
    else:
        print(result.to_string(index=False))


if __name__ == "__main__":
    main()
