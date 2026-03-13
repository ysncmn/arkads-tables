# 📊 Arkad's Tables

Borsa İstanbul şirketlerinin finansal tablolarını ve rasyolarını analiz eden Streamlit tabanlı web uygulaması.

## ✨ Özellikler

- 🔍 **Şirket Arama**: Şirket adı veya BIST kodu ile arama
- 📈 **Finansal Tablolar**: Gelir Tablosu, Bilanço, Nakit Akışı
- 📊 **Otomatik Rasyolar**: PD/DD, FAVÖK, ROE, ROA, Cari Oran, vb.
- 🎯 **Özel Rasyo Oluşturucu**: Kendi finansal metriklerinizi oluşturun
- 📉 **İnteraktif Grafikler**: Plotly ile dinamik görselleştirme
- 💾 **Dışa Aktarma**: CSV formatında indirme

## 🛠️ Kurulum

### 1. Gerekli Paketleri Yükleyin

```bash
pip install -r requirements.txt
```

### 2. Uygulamayı Çalıştırın

```bash
streamlit run app.py
```

Tarayıcınız otomatik olarak açılacaktır: `http://localhost:8501`

## 📁 Proje Yapısı

```
mali-analiz/
├── app.py                      # Ana sayfa
├── requirements.txt            # Python paketleri
├── README.md                   # Bu dosya
├── utils/
│   ├── __init__.py
│   ├── borsa_api.py           # borsapy wrapper
│   └── calculators.py         # Rasyo hesaplamaları
└── pages/
    ├── 1_💼 Mali Tablolar.py   # Finansal tablolar
    ├── 2_📊 Rasyolar.py        # Hazır rasyolar
    └── 3_🎯 Özel Rasyolar.py   # Kullanıcı tanımlı rasyolar
```

## 🚀 Kullanım

### 1. Şirket Seçin
- Ana sayfada şirket adı veya sembol girin (örn: THYAO, AKBNK)
- Veya örnek şirketlerden birini seçin

### 2. Finansal Tabloları İnceleyin
- **Gelir Tablosu**: Gelir ve gider kalemleri
- **Bilanço**: Varlık ve kaynak yapısı
- **Nakit Akışı**: Nakit giriş-çıkışları

### 3. Rasyo Analizi Yapın
- Otomatik hesaplanan rasyoları görün
- Zaman serisi grafikleri ile trendleri analiz edin
- Farklı grafik tiplerini deneyin

### 4. Özel Rasyolar Oluşturun
- İstediğiniz iki kalemi seçin
- Kendi rasonuzu oluşturun
- Grafiklerle görselleştirin

## 📦 Kullanılan Teknolojiler

- **Backend**: Python + Streamlit
- **Veri Kaynağı**: borsapy
- **Grafikler**: Plotly
- **Veri İşleme**: Pandas

## 🎨 Örnek Rasyo Formülleri

| Rasyo | Formül |
|-------|--------|
| Net Kar Marjı | (Net Kar / Net Satış) × 100 |
| ROE | (Net Kar / Özsermaye) × 100 |
| ROA | (Net Kar / Toplam Varlık) × 100 |
| Cari Oran | Dönen Varlıklar / Kısa Vadeli Yükümlülükler |
| Borç/Özsermaye | Toplam Yükümlülük / Özsermaye |

## 🌐 Deploy

### Streamlit Cloud
1. Kodunuzu GitHub'a push edin
2. [Streamlit Cloud](https://streamlit.io/cloud)'a gidin
3. Repository'nizi bağlayın
4. Deploy edin!

### Railway / Render
Alternatif platformları da kullanabilirsiniz.

## ⚠️ Disclaimer

Bu uygulama yatırım tavsiyesi değildir. Finansal veriler sadece bilgilendirme amaçlıdır.

## 📝 Lisans

MIT License

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit edin (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

---

Made with ❤️ by Claude Code
