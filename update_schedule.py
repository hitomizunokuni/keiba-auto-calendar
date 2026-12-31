import os
import json
import time
import urllib.request
from datetime import datetime

api_key = os.environ["GEMINI_API_KEY"]

host = "generativelanguage" + ".googleapis.com"
url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

now = datetime.now()
y, m = now.year, now.month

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

    try:
        with urllib.request.urlopen(req) as res:
            result = json.loads(res.read().decode("utf-8"))
            text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                all_schedule.update(parsed)
            print(f"{target_ym} を取得しました（{len(parsed)}件）")
    except Exception as e:
        print(f"{target_ym} の取得でエラーが発生しました: {e}")

    # 次の月へ進める（12月を超えたら自動で翌年の1月になる）
    m += 1
    if m > 12:
        m = 1
        y += 1

    # APIの連続リクエスト制限を避けるため少し待機
    time.sleep(2)

# 日付順にきれいに並べて保存
sorted_schedule = dict(sorted(all_schedule.items()))
with open("schedule.json", "w", encoding="utf-8") as f:
    json.dump(sorted_schedule, f, ensure_ascii=False, indent=2)
