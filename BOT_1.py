import asyncio
import time
import requests
from bs4 import BeautifulSoup
from tradingview_ta import TA_Handler, Interval
from telegram import Bot
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# --- 1. AYARLAR ---
TELEGRAM_TOKEN = '8742621098:AAEvMPNQsynBdN2X3Un-7ObN2UHv2dtGASQ'
CHAT_ID = '8054932264'
HISSE = "OTKAR"

# --- 2. RENDER UYUMU (WEB SERVER) ---
class SimpleServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Hisse Botu Calisiyor!")

def run_server():
    server = HTTPServer(('0.0.0.0', 10000), SimpleServer)
    server.serve_forever()

# --- 3. VERİ TOPLAMA FONKSİYONLARI ---

def get_detailed_news():
    all_headlines = []
    search_queries = [
        f"{HISSE} hisse haberleri kap",
        "savunma sanayii yeni projeler",
        "otomotiv sektörü güncel haberler türkiye",
        "türkiye ekonomi gündemi faiz"
    ]
    headers = {'User-Agent': 'Mozilla/5.0'}
    for query in search_queries:
        try:
            url = f"https://www.google.com/search?q={query}"
            response = requests.get(url, headers=headers, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')
            headlines = [h.get_text() for h in soup.find_all('h3')][:3]
            all_headlines.extend(headlines)
        except: continue
    return list(set(all_headlines)) if all_headlines else ["Haber verisi çekilemedi."]

def get_technical():
    try:
        handler = TA_Handler(symbol=HISSE, exchange="BIST", screener="turkey", interval=Interval.INTERVAL_1_DAY)
        return handler.get_analysis().summary
    except: return "Teknik analiz alınamadı."

# --- 4. RAPOR GÖNDERİM FONKSİYONU ---

async def send_advanced_report():
    print(f"[{time.strftime('%H:%M:%S')}] Rapor hazırlanıyor...")
    news_list = get_detailed_news()
    tech = get_technical()
    
    haber_metni = "\n".join([f"• {n}" for n in news_list[:10]])
    
    if isinstance(tech, dict):
        tech_metni = (f"📊 *Sinyal:* {tech['RECOMMENDATION']}\n"
                      f"🟢 Al: {tech['BUY']} | 🔴 Sat: {tech['SELL']}")
    else: tech_metni = tech

    report = (f"🚀 *{HISSE} BULUT RAPORU*\n"
              f"📅 {time.strftime('%d/%m/%Y | %H:%M')}\n\n"
              f"📰 *GENİŞ GÜNDEM:*\n{haber_metni}\n\n"
              f"⚙️ *TEKNİK:* {tech_metni}")
    
    try:
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=CHAT_ID, text=report, parse_mode='Markdown')
        print("✅ Telegram mesajı gönderildi!")
    except Exception as e:
        print(f"❌ Telegram Hatası: {e}")

# --- 5. ANA DÖNGÜ ---

async def main():
    # Render'ın uyumasını engellemek için server'ı başlat
    threading.Thread(target=run_server, daemon=True).start()
    
    # İlk çalıştırmada hemen bir rapor at
    await send_advanced_report()
    
    print("🤖 Bot 7/24 aktif modda çalışıyor...")
    while True:
        now = time.strftime("%H:%M")
        if now in ["10:05", "13:30", "17:30"]:
            await send_advanced_report()
            await asyncio.sleep(65)
        await asyncio.sleep(30)

if __name__ == "__main__":
    asyncio.run(main())
