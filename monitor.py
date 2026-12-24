import os, json, urllib.request, urllib.parse, html
from datetime import datetime, timezone

def request(url, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type":"application/json","User-Agent":"PSIC-Public-News/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def main():
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat = os.environ["TELEGRAM_REVIEW_CHAT_ID"]
    if chat.startswith("@") or not chat.isdigit():
        raise ValueError("Use a private individual review chat numeric ID")
    try:
        request("https://api.telegram.org/bot"+token+"/sendMessage", {"chat_id":chat,"text":"PSIC | اختبار الاتصال بالمراجعة الخاصة"})
        print("Telegram review connection OK")
    except Exception:
        raise RuntimeError("Telegram connection failed; check secrets and start the bot") from None
    appname = os.environ.get("RELIEFWEB_APPNAME", "").strip()
    if not appname:
        print("Telegram test passed; news source disabled until an approved ReliefWeb appname is configured")
        return
    payload = {"limit":10,"sort":["date.created:desc"],"filter":{"field":"country.iso3","value":"pse"},"fields":{"include":["title","url","date.created","source.name"]}}
    reports = request("https://api.reliefweb.int/v2/reports?appname="+urllib.parse.quote(appname),payload)
    lines = ["PSIC | موجز للمراجعة البشرية", "المصدر التجميعي: ReliefWeb", "تحقق من البيان الأصلي قبل النشر.", ""]
    for item in reports.get("data",[]):
        f=item["fields"]
        lines.extend([f.get("title","")[:220], " / ".join(s.get("name","") for s in f.get("source",[]))[:150], f.get("url",""), ""])
    if not reports.get("data"):
        lines.append("لا توجد نتائج.")
    message="\n".join(lines)
    try:
        request("https://api.telegram.org/bot"+token+"/sendMessage",{"chat_id":chat,"text":message[:3900],"link_preview_options":{"is_disabled":True}})
    except Exception:
        raise RuntimeError("Telegram delivery failed; verify secrets and chat access") from None

if __name__ == "__main__":
    main()
