import os
import json
import urllib.request
from datetime import datetime, timedelta

api_key = os.environ["GEMINI_API_KEY"]

now = datetime.now()
next_m = now.replace(day=28) + timedelta(days=4)
ym_list = f"{now.year}年{now.month}月 と {next_m.year}年{next_m.month}月"

prompt = (
    f"日本の競馬（JRA中央競馬および主要な地方重賞）の {ym_list} の開催日程と"
    "主な重賞レースを、日付（YYYY-MM-DD）をキー、開催場とレース名を値とするJSONオブジェクトで出力してください。"
    '例: {"2027-01-05": "中山・京都 (中山金杯・京都金杯)"}'
)

host = "generativelanguage" + ".googleapis.com"
url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {"responseMimeType": "application/json"}
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as res:
    result = json.loads(res.read().decode("utf-8"))
    text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
    parsed = json.loads(text)

with open("schedule.json", "w", encoding="utf-8") as f:
    json.dump(parsed, f, ensure_ascii=False, indent=2)
