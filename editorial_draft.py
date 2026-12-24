import argparse
import json
from urllib.parse import urlparse

CATEGORIES = {"مدنية", "إنسانية", "صحية", "تعليمية"}

def link(value):
    p = urlparse(value)
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        raise ValueError("An original HTTPS source link is required")
    return value

def draft(item):
    category = item["category"]
    if category not in CATEGORIES:
        raise ValueError("Unsupported editorial category")
    for key in ("title", "summary", "source", "date"):
        if not isinstance(item[key], str) or not item[key].strip():
            raise ValueError("Missing editorial field: " + key)
    lines = ["PSIC | مسودة للمراجعة التحريرية", "━━━━━━━━━━━━━━",
             category + " | " + item["title"], "", item["summary"], "",
             "المصدر: " + item["source"], "التاريخ: " + item["date"],
             link(item["url"])]
    for media in item.get("media", []):
        if not media.get("credit"):
            raise ValueError("Media attribution required")
        lines.extend(["المادة المرئية: " + media["credit"], link(media["url"])])
    lines.extend(["━━━━━━━━━━━━━━", "@PSIC_Official", "غير معتمدة للنشر"])
    return "\n".join(lines)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Format manually verified civilian news drafts")
    parser.add_argument("input", help="JSON file containing editor-supplied source and summary")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as file:
        print(draft(json.load(file)))
