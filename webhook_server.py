"""
TradingView → Telegram Alert Bot [Benz]
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json, urllib.request, urllib.parse, os

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "8653323138:AAGO_KqOmIoNM3kvdXbKlX9LbFlHpB_so08")
CHAT_ID        = os.environ.get("CHAT_ID",        "492421376")

def send_telegram(message: str):
    url  = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"
    }).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data, method="POST"), timeout=10)
        print(f"✅ Sent to Telegram")
    except Exception as e:
        print(f"❌ Error: {e}")

def format_message(data: dict) -> str:
    signal   = data.get("signal",   "SIGNAL")
    symbol   = data.get("symbol",   "ETH/USDT")
    tf       = data.get("tf",       "1H")
    price    = data.get("price",    "")
    zone     = data.get("zone",     "")
    strength = data.get("strength", "")
    volume   = data.get("volume",   "")
    macd     = data.get("macd",     "")
    rsi      = data.get("rsi",      "")
    div      = data.get("div",      "")
    targets  = data.get("targets",  "")

    if any(x in signal.upper() for x in ["SELL","SHORT","BEAR"]):
        icon = "🔴"
    elif any(x in signal.upper() for x in ["BUY","LONG","BULL"]):
        icon = "🟢"
    else:
        icon = "⚡"

    msg  = f"{icon} <b>{signal} — {symbol} {tf}</b>\n"
    msg += f"━━━━━━━━━━━━━━━━━━━\n"
    if price:    msg += f"💰 Цена: <b>${price}</b>\n"
    if zone:     msg += f"📍 Зона: {zone}" + (f" 💧{strength}%" if strength else "") + "\n"
    if volume:   msg += f"📊 Объём: {volume}\n"
    if macd:     msg += f"📈 MACD: {macd}\n"
    if rsi:      msg += f"📉 RSI: {rsi}\n"
    if div and div != "нет сигнала": msg += f"↗️ Дивергенция: {div}\n"
    if targets:  msg += f"🎯 Цели: {targets}\n"
    msg += f"━━━━━━━━━━━━━━━━━━━\n⏰ TradingView • @Benz0006"
    return msg

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
            try:
                data = json.loads(body)
            except:
                data = {"signal": body, "symbol": "ETH/USDT", "tf": "1H"}
            send_telegram(format_message(data))
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        except Exception as e:
            print(f"Error: {e}"); self.send_response(500); self.end_headers()

    def do_GET(self):
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Benz Trading Bot is running! 🚀")

    def log_message(self, fmt, *args):
        print(f"[{self.address_string()}] {fmt % args}")

if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", 8080))
    print(f"🚀 Bot started on port {PORT}")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
