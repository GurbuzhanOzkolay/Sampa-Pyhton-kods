import pyodbc
import pandas as pd
import matplotlib.pyplot as plt

# 1. MS SQL SERVER BAĞLANTI AYARLARI (Windows Authentication)
conn_str = (
    "Driver={ODBC Driver 17 for SQL Server};"  # SQL Server sürücüsü
    "Server=GURBUZHAN\\sqlexpress;"            # Senin bilgisayarındaki sunucu adı
    "Database=Sampa_IIoT_Analytics;"           # SQL'de oluşturduğumuz veritabanı adı
    "Trusted_Connection=yes;"                  # Şifresiz Windows oturumu ile bağlanma
)

print("Sampa Veri Tabanına bağlanmaya çalışılıyor...")

try:
    # Veritabanına bağlantı açılıyor
    conn = pyodbc.connect(conn_str)
    print("BAĞLANTI BAŞARILI: Sampa SQL Server Veri Tabanına Bağlanıldı!\n")
except Exception as e:
    print("\nBAĞLANTI HATASI! Lütfen şunları kontrol et:")
    print("1. SQL Server'ın (SQLEXPRESS) bilgisayarında açık ve çalışır olduğundan emin ol.")
    print("2. Eğer hata alırsan 'Driver 17' yerine 'Driver 18' veya 'SQL Server' yazmayı dene.")
    print("Alınan Hata Detayı:", e)
    exit()

# 2. SQL'DE YAZDIĞIMIZ OEE HESAPLAMA SORGUSU
query = """
SELECT 
    m.makine_adi,
    ROUND(
        (100.0 * ((ul.toplam_uretim * 100.0) / (m.hedef_hiz_dakika * ul.planlanan_sure_dk)) * (((ul.toplam_uretim - ISNULL((SELECT SUM(khl.hatali_urun_adedi) 
                                            FROM Kalite_Hata_Loglari khl 
                                            WHERE khl.log_id = ul.log_id), 0)) * 100.0) / ul.toplam_uretim)
        ) / 10000.0, 2
    ) AS Toplam_OEE_Yuzde
FROM Uretim_Loglari ul
JOIN Makineler m ON ul.makine_id = m.makine_id;
"""

# 3. VERİYİ SQL'DEN PANDAS TABLOSUNA ÇEKME
df = pd.read_sql(query, conn)
conn.close() # Veriyi aldık, bağlantıyı kapatıyoruz

print("Veri Tabanından Canlı Gelen OEE Sonuçları:")
print(df)
print("-" * 50)

# 4. GRAFİK OLUŞTURMA (İŞ ZEKASI / RAPORLAMA)
plt.figure(figsize=(9, 5))
renkler = ['#005A9C', '#FF7F0E', '#2CA02C'] # Sampa kurumsal renklerine yakın tonlar
bars = plt.bar(df['makine_adi'], df['Toplam_OEE_Yuzde'], color=renkler, width=0.5)

# Grafik Süslemeleri
plt.title('SAMPA Otomotiv - Üretim Hatları OEE (Verimlilik) Grafiği', fontsize=12, fontweight='bold', pad=15)
plt.xlabel('Makineler', fontsize=10, labelpad=10)
plt.ylabel('OEE Oranı (%)', fontsize=10, labelpad=10)
plt.ylim(0, 110)
plt.grid(axis='y', linestyle='--', alpha=0.5)

# Sütunların üzerine yüzde değerlerini yazdırma
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 2, f"%{yval}", ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.show() # Grafiği ekrana basar

print ("Grafik başarıyla oluşturuldu")