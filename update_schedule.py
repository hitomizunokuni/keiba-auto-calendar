import os
import json
import ftplib
import urllib.request
from datetime import datetime, timedelta

api_key = os.environ["GEMINI_API_KEY"]
ftp_server = os.environ["FTP_SERVER"]
ftp_user = os.environ["FTP_USER"]
ftp_pass = os.environ["FTP_PASS"]

now = datetime.now()
next_m = now.replace(day=28) + timedelta(days=4)
ym_list = f"{now.year}年{now.month}月 と {next_m.year}年{next_m.month}月"

prompt = (
    f"日本の競馬（JRA中央競馬および主要な地方重賞）の {ym_list} の開催日程と"
    "主な重賞レースを、以下のJSON形式のみで出力してください。マークダウン記号は不要です。\n"
    '例: {"2027-01-05": "中山・京都 (中山金杯・京都金杯)"}'
)

host = "generativelanguage" + ".googleapis.com"
url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as res:
    result = json.loads(res.read().decode("utf-8"))
    text = result["candidates"][0]["content"]["parts"][0]["text"]
    text = text.replace("```json", "").replace("```", "").strip()
    json.loads(text)

with open("schedule.json", "w", encoding="utf-8") as f:
    f.write(text)

with ftplib.FTP(ftp_server) as ftp:
    ftp.login(ftp_user, ftp_pass)
    with open("schedule.json", "rb") as f:
        ftp.storbinary("STOR schedule.json", f)
