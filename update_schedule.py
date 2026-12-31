import os
import json
import time
import urllib.request
from datetime import datetime, timezone, timedelta

api_key = os.environ["GEMINI_API_KEY"]

host = "generativelanguage" + ".googleapis.com"
url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

# 日本時間（JST = UTC+9）で現在の日付を取得する
JST = timezone(timedelta(hours=9))
now = datetime.now(JST)
y, m = now.year, now.month

# 既存のschedule.jsonがあれば読み込んでおく（通信エラーで既存データが消えるのを防ぐ）
all_schedule = {}
if os.path.exists("schedule.json"):
    try:
        with open("schedule.json", "r", encoding="utf-8") as f:
            all_schedule = json.load(f)
    except Exception:
        all_schedule = {}

# 今月から先12か月分（1年分）を1か月ずつ取得して合体する
for i in range(12):
    target_ym = f"{y}年{m}月"
    prompt = (
        f"日本の競馬（JRA中央競馬および主要な地方重賞）の {target_ym} の開催日程と"
        "主な重賞レースを、日付（YYYY-MM-DD）をキー、開催場とレース名を値とするJSONオブジェクトで出力してください。"
        f'例: {{"{y}-{m:02d}-05": "中山・京都 (中山金杯・京都金杯)"}}'
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

    success = False
    # 最大3回まで再試行（リトライ）
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req) as res:
                result = json.loads(res.read().decode("utf-8"))
                text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
                parsed = json.loads(text)
                if isinstance(parsed, dict) and len(parsed) > 0:
                    all_schedule.update(parsed)
                    print(f"{target_ym} を取得しました（{len(parsed)}件）")
                    success = True
                    break
        except Exception as e:
            print(f"{target_ym} 取得失敗 (試行 {attempt + 1}/3): {e}")
            time.sleep(20)

    if not success:
        print(f"【警告】{target_ym} の取得に失敗しました")

    # 次の月へ進める（12月を超えたら自動で翌年の1月になる）
    m += 1
    if m > 12:
        m = 1
        y += 1

    # APIの連続リクエスト制限を避けるため10秒待機
    time.sleep(10)

# 日付順にきれいに並べて保存
sorted_schedule = dict(sorted(all_schedule.items()))
with open("schedule.json", "w", encoding="utf-8") as f:
    json.dump(sorted_schedule, f, ensure_ascii=False, indent=2)
