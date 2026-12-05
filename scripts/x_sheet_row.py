"""「X運用リスト」に書く1日分の行を作る（毎朝7時20分ごろのClaudeの定期タスクが使う）。

使い方：python3 scripts/x_sheet_row.py [YYYY-MM-DD]（省略時は日本時間の今日）
出力：A〜H列の値と、R列（メモ）の値をJSONで出す。
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x_post import build_text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WD = "月火水木金土日"


def zenkaku(text):
    """Xの数え方での全角換算の文字数（URLは1本23、全角1字は2、半角1字は1で数えて2で割る）"""
    w = 0
    for part in re.split(r"(https?://\S+)", text):
        if re.match(r"https?://", part):
            w += 23
            continue
        for ch in part:
            o = ord(ch)
            w += 1 if (o <= 0x10FF or 0x2000 <= o <= 0x200D or 0x2010 <= o <= 0x201F or 0x2032 <= o <= 0x2037) else 2
    return round(w / 2, 1)


def main():
    day = sys.argv[1] if len(sys.argv) > 1 else datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
    issues = {i["date"]: i for i in json.load(open(os.path.join(ROOT, "zakkuri.json"), encoding="utf-8"))["issues"]}
    log_path = os.path.join(ROOT, "x_post_log.json")
    log = {r["date"]: r for r in json.load(open(log_path, encoding="utf-8"))} if os.path.exists(log_path) else {}
    d = date.fromisoformat(day)
    first, n, z = "", "", ""
    if day in issues:
        t = build_text(issues[day])
        first, n, z = t.splitlines()[0], len(issues[day]["items"]), zenkaku(t)
    if day in log:
        r = log[day]
        status, url = "投稿済み", r["url"]
        hm = r["posted_at"][11:]
        memo = f"{d.month}/{d.day} {int(hm[:2])}:{hm[3:]}に投稿"
    elif day not in issues:
        status, url, memo = "お休み", "", "ざっくりニュースなし（投稿せず）"
    else:
        status, url, memo = "失敗", "", "ざっくりニュースはあるが投稿されず（仕組みの確認が必要）"
    row = [d.strftime("%Y/%m/%d"), WD[d.weekday()], "毎日ざっくりニュース", first, n, z, url, status]
    print(json.dumps({"date": d.strftime("%Y/%m/%d"), "A_H": row, "R": memo}, ensure_ascii=False))


if __name__ == "__main__":
    main()
