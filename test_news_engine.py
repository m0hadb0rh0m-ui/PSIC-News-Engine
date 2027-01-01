import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from email.utils import format_datetime
from news_engine import (canonical, normalized, parse_feed, now, fingerprint, duplicate,
                         format_message, reserve, rewrite, embed, validate_draft, destinations)

class NewsTests(unittest.TestCase):
    def item(self, title="افتتاح مركز تعليمي جديد في المدينة", url="https://example.org/news/1"):
        return {"title":title,"summary":"بدأ المركز تقديم خدمات تعليمية لجميع الطلاب في المدينة.",
                "url":url,"source":"Example","date":now().isoformat(),"region":"فلسطين"}
    def draft(self):
        return {"title":"مركز تعليمي جديد يفتح أبوابه","summary":"افتتح المركز أبوابه للطلاب.",
                "event":"افتتاح مركز تعليمي بالمدينة","category":"تعليم","region":"فلسطين","usable":True,"sensitive":False}
    def test_normalization(self):
        self.assertEqual(normalized("إفتتاحُ مدرسة"), normalized("افتتاح مدرسه"))
    def test_url(self):
        self.assertEqual(canonical("https://example.org/news/1/?utm_source=x#abc"),"https://example.org/news/1")
        with self.assertRaises(ValueError):
            canonical("http://example.org/x")
    def test_duplicate_url(self):
        self.assertTrue(duplicate(fingerprint(self.item("عنوان مختلف")), [fingerprint(self.item())]))
    def test_duplicate_title(self):
        self.assertTrue(duplicate(fingerprint(self.item(url="https://elsewhere.org/x")), [fingerprint(self.item())]))
    def test_duplicate_event(self):
        a=fingerprint(self.item(),self.draft(),[1,0])
        b=fingerprint(self.item("Different headline","https://example.org/2"),self.draft(),[0,1])
        self.assertTrue(duplicate(b,[a]))
    def test_semantic(self):
        draft=self.draft(); draft["event"]="مركز جديد للتعليم"
        a=fingerprint(self.item(),self.draft(),[1,.02])
        b=fingerprint(self.item("A school center opens","https://example.org/2"),draft,[1,.03])
        self.assertTrue(duplicate(b,[a]))
        b["vector"]=[0,1]
        self.assertFalse(duplicate(b,[a]))
    def test_feed(self):
        date=format_datetime(now())
        xml=f"""<rss><channel><item><title>افتتاح مركز تعليمي جديد في فلسطين</title><description>افتتح المركز أبوابه للطلاب ويقدم خدمات تعليمية متنوعة.</description><link>https://example.org/1</link><pubDate>{date}</pubDate></item>
        <item><title>معلومات عن قصف</title><description>تقرير يتضمن معلومات غير مناسبة للنشر الآلي.</description><link>https://example.org/2</link><pubDate>{date}</pubDate></item>
        <item><title>خبر قديم عن الاقتصاد العالمي</title><description>تقرير عن الأوضاع الاقتصادية خلال العام السابق.</description><link>https://example.org/3</link><pubDate>Wed, 01 Jan 2020 00:00:00 GMT</pubDate></item></channel></rss>"""
        self.assertEqual(len(parse_feed(xml.encode(),{"name":"Test","region":"فلسطين"})),1)
    def test_atom(self):
        xml=f"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>New educational center opens in town</title><summary>Students can enroll in a range of courses at the new center.</summary><link href="https://example.org/news"/><published>{now().isoformat()}</published></entry></feed>"""
        self.assertEqual(len(parse_feed(xml.encode(),{"name":"Test","region":"عالمي"})),1)
    def test_format(self):
        message=format_message(self.item(),self.draft())
        self.assertIn("مسودة آلية",message)
        self.assertIn("https://example.org/news/1",message)
        self.assertNotIn("مسودة آلية",format_message(self.item(),self.draft(),True))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            state=Path(folder)/"state.json"
            history=[]
            with patch("news_engine.git_save") as save:
                reserve(state,history,fingerprint(self.item()),True)
                save.assert_called_once_with(state.parent)
                self.assertTrue(state.exists())
    def test_rewrite(self):
        import json
        output={"status":"completed","output":[{"content":[{"type":"output_text","text":json.dumps(self.draft())}]}]}
        with patch("news_engine.ai",return_value=output):
            self.assertEqual(rewrite(self.item())["category"],"تعليم")
        with patch("news_engine.ai",return_value={"status":"incomplete"}):
            with self.assertRaises(ValueError): rewrite(self.item())
    def test_local_rewrite(self):
        import json
        with patch.dict("os.environ",{"PSIC_AI_BACKEND":"ollama"}):
            with patch("news_engine.ollama",return_value={"done":True,"done_reason":"stop","message":{"content":json.dumps(self.draft())}}):
                self.assertEqual(rewrite(self.item())["category"],"تعليم")
    def test_local_embedding(self):
        with patch.dict("os.environ",{"PSIC_AI_BACKEND":"ollama"}):
            with patch("news_engine.ollama",return_value={"embeddings":[[0.01]*1024]}):
                self.assertEqual(len(embed("خبر مدني")),1024)
    def test_gaza_label(self):
        item=self.item();item["gaza"]=True
        self.assertIn("قطاع غزة",format_message(item,self.draft()))
    def test_new_numbers_review(self):
        draft=self.draft();draft["summary"]="افتتح المركز أبوابه لـ 500 طالب."
        self.assertTrue(validate_draft(self.item(),draft)["sensitive"])
    def test_telegram_access(self):
        answers=[{"id":123},{"type":"private"},{"type":"channel"},{"status":"administrator","can_post_messages":True}]
        with patch.dict("os.environ",{"TELEGRAM_REVIEW_CHAT_ID":"123","TELEGRAM_CHANNEL_ID":"@PSIC_Official","PSIC_AUTO_PUBLIC":"true"}):
            with patch("news_engine.telegram_api",side_effect=answers):
                self.assertEqual(destinations(),{"review":"123","public":"@PSIC_Official"})
    def test_embedding(self):
        with patch("news_engine.ai",return_value={"data":[{"embedding":[0.1]*256}]}):
            self.assertEqual(len(embed("حدث")),256)

if __name__=="__main__":
    unittest.main()
