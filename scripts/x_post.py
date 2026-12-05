"""毎朝、その日の「毎日ざっくりニュース」をXに投稿する。

- zakkuri.json から日本時間の今日の分を探し、運用計画3-2の型で投稿文を作る。
- 鍵はGitHubの秘密情報（X_API_KEY など4つ）から読む。ファイルには書かない。
- 停止スイッチ：リポジトリの一番上に「X投稿を止める.txt」があれば投稿しない。
- 同じ日を二度投稿しないよう、x_post_log.json に投稿した日とURLを残す。
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOP_FILE = os.path.join(ROOT, "X投稿を止める.txt")
LOG_FILE = os.path.join(ROOT, "x_post_log.json")
TOP_URL = "https://robotaxi-lab.com/"
HASHTAGS = "#ロボタクシー #ロボレンタカー"
MARKS = "①②③④⑤⑥⑦⑧⑨"


def build_text(issue):
    d = datetime.strptime(issue["date"], "%Y-%m-%d")
    lines = [f"【毎日ざっくりニュース {d.month}/{d.day}】", f"💬{issue['comment']}"]
    # サイトのX用の文に入っている短い見出し（・で始まる行）を優先して使う
    short = [l[1:].strip() for l in issue.get("x_post", "").splitlines() if l.startswith("・")]
    items = issue["items"]
    if len(short) != len(items):
        short = [it["head"] for it in items]
    for i, (head, it) in enumerate(zip(short, items)):
        lines.append(f"{MARKS[i]}{head}")
        lines.append(it["link"])
    lines.append(f"→ {TOP_URL}")
    lines.append(HASHTAGS)
    return "\n".join(lines)


def main():
    dry_run = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
    target = os.environ.get("TARGET_DATE", "").strip()
    today = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
    date = target or today

    if os.path.exists(STOP_FILE) and not dry_run:
        print("停止スイッチがあるため投稿しません。")
        return

    log = json.load(open(LOG_FILE, encoding="utf-8")) if os.path.exists(LOG_FILE) else []
    if any(r["date"] == date for r in log) and not dry_run:
        print(f"{date} の分はすでに投稿済みです。")
        return

    data = json.load(open(os.path.join(ROOT, "zakkuri.json"), encoding="utf-8"))
    issue = next((i for i in data["issues"] if i["date"] == date), None)
    if issue is None:
        print(f"zakkuri.json に {date} の分がありません。投稿しません。")
        return

    text = build_text(issue)
    print("----- 投稿文 -----")
    print(text)
    print("------------------")
    if dry_run:
        print("テストのため投稿しません。")
        return

    # 7時より前に起動したときは、7時まで待つ（日本時間）
    if not target:
        jst = timezone(timedelta(hours=9))
        now = datetime.now(jst)
        seven = now.replace(hour=7, minute=0, second=0, microsecond=0)
        if now < seven:
            wait = (seven - now).total_seconds()
            print(f"7時まで {int(wait // 60)} 分待ちます。")
            time.sleep(wait)

    from requests_oauthlib import OAuth1Session

    session = OAuth1Session(
        os.environ["X_API_KEY"],
        client_secret=os.environ["X_API_SECRET"],
        resource_owner_key=os.environ["X_ACCESS_TOKEN"],
        resource_owner_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )
    res = session.post("https://api.x.com/2/tweets", json={"text": text}, timeout=30)
    print("Xの応答:", res.status_code, res.text)
    if res.status_code not in (200, 201):
        sys.exit(1)

    tweet_id = res.json()["data"]["id"]
    url = f"https://x.com/robotaxi_rcar/status/{tweet_id}"
    log.insert(0, {
        "date": date,
        "posted_at": datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M"),
        "url": url,
        "chars": len(text),
        "news_count": len(issue["items"]),
        "first_line": text.splitlines()[0],
    })
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    print("投稿しました:", url)


if __name__ == "__main__":
    main()
