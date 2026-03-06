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

# --- 2. RENDER İÇİN BASİT WEB SUNUCU (UYUMAYI ENGELLER) ---
class SimpleServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot Aktif!")

def run_server():
    server = HTTPServer(('0.0.0.0', 10000), SimpleServer)
    server.serve_forever()

# --- 3. VERİ VE RAPOR FONKSİYONLARI ---
# (Daha önceki haber ve teknik analiz fonksiyonlarını buraya ekle...)

async def main():
    # Web sunucusunu arka planda başlat
    threading.Thread(target=run_server, daemon=True).start()
    
    # Botun ana döngüsü
    await send_advanced_report() # İlk açılışta gönder
    while True:
        now = time.strftime("%H:%M")
        if now in ["10:05", "13:30", "17:30"]:
            await send_advanced_report()
            await asyncio.sleep(65)
        await asyncio.sleep(30)

if __name__ == "__main__":
    asyncio.run(main())
