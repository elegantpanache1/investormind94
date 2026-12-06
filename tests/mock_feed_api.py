import json, time, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
now = int(time.time())
ITEMS = [
 {'id': '4e5ee38ffa72', 'time': now - 600, 'kind': 'news', 'text': "🇯🇵 BOJ has told Japan government it plans to raise rate to 1.5% next week, Kyodo reports, per Reuters.",
  'source': 'Business Recorder', 'link': 'https://www.brecorder.com/x', 'category': 'ECONOMY', 'summary': 'The Bank of Japan has told the government it plans to raise interest rates next week, Kyodo reported, citing sources.',
  'images': ['/media/news_ae06db447befeb5d_1.png'], 'source_image': None},
 {'id': 'e3adb6fa46b6', 'time': now - 5 * 3600, 'kind': 'news', 'text': 'US Federal Reserve expected to raise rates as inflation bites, per AFP.',
  'source': 'Gulf News', 'link': 'https://gulfnews.com/y', 'category': 'ECONOMY', 'summary': '', 'images': [], 'source_image': None},
 {'id': 'a1b2c3d4e5f6', 'time': now - 3 * 86400, 'kind': 'news', 'text': '🚨 BREAKING: Bitcoin $BTC falls below $42,000 as leveraged traders exit, per CoinDesk.',
  'source': 'CoinDesk', 'link': 'https://coindesk.com/z', 'category': 'CRYPTO', 'summary': 'x' * 500, 'images': [], 'source_image': None},
 {'id': 'ffffffffffff', 'time': now - 100, 'kind': 'alert', 'text': '🟢 BITCOIN PRICE: $44,500 $BTC.', 'source': '', 'link': None, 'category': '', 'summary': '', 'images': [], 'source_image': None},
]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if 'down' in sys.argv:
            self.send_response(503); self.end_headers(); return
        if u.path != '/api/feed.json':
            b = json.dumps({'updated': now, 'items': []}).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*'); self.end_headers(); self.wfile.write(b); return
        it = ITEMS
        if 'id' in q: it = [i for i in it if i['id'] == q['id'][0]]
        if 'kind' in q: it = [i for i in it if i['kind'] == q['kind'][0]]
        if 'category' in q: it = [i for i in it if i['category'] == q['category'][0]]
        if 'before' in q: it = [i for i in it if i['time'] < float(q['before'][0])]
        it = it[:int(q.get('limit', ['30'])[0])]
        b = json.dumps({'updated': now, 'items': it}).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
ThreadingHTTPServer(('127.0.0.1', 8799), H).serve_forever()
