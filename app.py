import os
import datetime
import requests
from flask import Flask, render_template, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
from database import save_rates, get_latest_rates

load_dotenv()  # .env dosyasını oku

# Ücretsiz API kullanıyoruz
API_URL = "https://api.exchangerate-api.com/v4/latest/USD"

app = Flask(__name__)

def fetch_and_store():
    """API'den USD bazlı kurları çekip veritabanına kaydet."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] Kurlar çekiliyor...")

    try:
        resp = requests.get(API_URL, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        if "rates" not in data:
            print("⚠️ Beklenmeyen API yanıtı formatı.")
            return

        save_rates("USD", data["rates"])
        print("✅ Kurlar başarılı şekilde kaydedildi.")

    except Exception as e:
        print(f"❌ API hatası: {e}")

# Başlangıçta bir kez çalıştır
fetch_and_store()

# Her saat başı veri çek
scheduler = BackgroundScheduler()
scheduler.add_job(fetch_and_store, trigger="cron", minute=0)
scheduler.start()

@app.route("/")
def index():
    """Ana sayfa: tablo görünümü."""
    rates = get_latest_rates()
    date = rates[0].date if rates else "Veri yok"
    return render_template("index.html", rates=rates, date=date)

@app.route("/api/rates")
def api_rates():
    """JSON endpoint: güncel kurları döner."""
    rates = get_latest_rates()
    return jsonify({r.currency: r.rate for r in rates})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)