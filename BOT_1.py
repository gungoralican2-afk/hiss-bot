import asyncio
import time
import requests
from bs4 import BeautifulSoup
from tradingview_ta import TA_Handler, Interval
from telegram import Bot

# --- 1. AYARLAR ---
TELEGRAM_TOKEN = '8742621098:AAEvMPNQsynBdN2X3Un-7ObN2UHv2dtGASQ'
CHAT_ID = '8054932264'
HISSE = "OTKAR"

# --- 2. VERİ TOPLAMA FONKSİYONLARI ---

def get_detailed_news():
    """Hisse, Sektör ve Ekonomi haberlerini hibrit şekilde toplar"""
    all_headlines = []
    # Arama kriterlerini genişletiyoruz
    search_queries = [
        f"{HISSE} hisse haberleri kap",
        "savunma sanayii yeni projeler haber",
        "otomotiv sektörü güncel haberler türkiye",
        "türkiye ekonomi gündemi faiz dolar"
    ]
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    for query in search_queries:
        try:
            url = f"https://www.google.com/search?q={query}"
            response = requests.get(url, headers=headers, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')
            # Her kategoriden en önemli 2-3 başlığı al
            headlines = [h.get_text() for h in soup.find_all('h3')][:3]
            all_headlines.extend(headlines)
        except:
            continue
            
    return list(set(all_headlines)) if all_headlines else ["Haber verisi çekilemedi."]

def get_technical():
    try:
        handler = TA_Handler(
            symbol=HISSE,
            exchange="BIST",
            screener="turkey",
            interval=Interval.INTERVAL_1_DAY
        )
        return handler.get_analysis().summary
    except:
        return "Teknik analiz verisi alınamadı."

# --- 3. RAPOR GÖNDERİM FONKSİYONU ---

async def send_advanced_report():
    print(f"[{time.strftime('%H:%M:%S')}] Genişletilmiş rapor hazırlanıyor...")
    
    news_list = get_detailed_news()
    tech = get_technical()
    
    # Haberleri daha düzenli bir metne dönüştür
    haber_metni = ""
    for i, n in enumerate(news_list[:12]): # Toplamda en önemli 12 başlık
        haber_metni += f"{i+1}. {n}\n"

    # Teknik Analiz Metni
    if isinstance(tech, dict):
        tech_metni = (f"📊 *Özet Sinyal:* {tech['RECOMMENDATION']}\n"
                      f"🟢 Al: {tech['BUY']} | 🔴 Sat: {tech['SELL']} | ⚪ Nötr: {tech['NEUTRAL']}")
    else:
        tech_metni = tech

    final_report = (
        f"🚀 *{HISSE} STRATEJİK GÜNDEM RAPORU*\n"
        f"📅 {time.strftime('%d/%m/%Y | %H:%M')}\n\n"
        f"📰 *SEKTÖREL VE EKONOMİK GÜNDEM:*\n{haber_metni}\n"
        f"⚙️ *TEKNİK GÖSTERGELER (Günlük):*\n{tech_metni}\n\n"
        f"💡 _Bilgi: Bu rapor Otokar ile birlikte Savunma, Otomotiv ve Ekonomi başlıklarını kapsar._"
    )
    
    try:
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=CHAT_ID, text=final_report, parse_mode='Markdown')
        print("✅ Genişletilmiş rapor gönderildi!")
    except Exception as e:
        print(f"❌ Mesaj hatası: {e}")

# --- 4. ANA DÖNGÜ ---
async def main():
    await send_advanced_report()
    while True:
        now = time.strftime("%H:%M")
        if now in ["10:05", "13:30", "17:30"]:
            await send_advanced_report()
            await asyncio.sleep(65)
        await asyncio.sleep(30)

if __name__ == "__main__":
    asyncio.run(main())