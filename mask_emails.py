"""
最新の ypclog CSV から、メールアドレスを伏せ字にする。

例会アルバムの本文には、発表者などの連絡先メールアドレスが含まれていることがある。
検索システムで再配布する必要はないので、置き換えてから公開する。
（元の記事は各行の URL から参照できる）

対象にする形
- 半角 @ / 全角 ＠ / [at] / (at) で書かれたアドレス
- 「xxxatyyy.ne.jp（atは＠）」のように at で崩して書いたアドレス

「@105円」「佐々木さん＠アルファ企画」のような、アドレスでない ＠ は残す。
"""
import os
import re
import sys

import pandas as pd

from csvfix import get_latest_ypclog_file

MASK = "［メールアドレス省略：元の記事を参照］"

_LOCAL = r"[A-Za-z0-9._%+\-]+"
_DOMAIN = r"[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}"

EMAIL_PATTERNS = [
    # 普通の書き方と、全角＠・[at]・(at) で書いたもの
    re.compile(_LOCAL + r"\s*(?:@|＠|\[at\]|\(at\)|（at）)\s*" + _DOMAIN),
    # at で崩して書き、直後に「（atは＠）」などと注記したもの
    re.compile(_LOCAL + r"at" + _DOMAIN + r"(?=\s*[（(]\s*at\s*は\s*[＠@])"),
]


def mask_text(text):
    """文字列中のメールアドレスを MASK に置き換え、(新しい文字列, 置換数) を返す。"""
    if not isinstance(text, str):
        return text, 0
    total = 0
    for pat in EMAIL_PATTERNS:
        text, n = pat.subn(MASK, text)
        total += n
    return text, total


def mask_latest_csv():
    path = get_latest_ypclog_file()
    if not path:
        return
    df = pd.read_csv(path, encoding="utf-8-sig")
    total = 0
    for col in df.columns:
        if df[col].dtype == object:
            results = df[col].map(mask_text)
            df[col] = results.map(lambda r: r[0])
            total += int(results.map(lambda r: r[1]).sum())
    if total == 0:
        print(f"{path}: メールアドレスは見つかりませんでした。")
        return
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"{path}: メールアドレス {total} 件を伏せ字にしました。")


if __name__ == "__main__":
    # スクリプトの場所を基準に ./csv を探す
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    sys.exit(mask_latest_csv())
