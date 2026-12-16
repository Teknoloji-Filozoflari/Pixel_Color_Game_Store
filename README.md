# Piksel Atölyesi mağazası

[Oyunun](https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game) indirilebilir içerikleri burada yönetilir. [ZIP paketleri](https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/releases/tag/content-v1) ve [yayın kontrolleri](https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/actions/workflows/publish.yml) ayrı izlenebilir.

İlk aktarımda [oyun sürümünden](https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game/commit/bd78d6a04546c1e5d9859a212082877bbdf83b5f) 13 paket, 1.173 boyama ve önizlemeler alındı. Beş çevrimdışı kategori oyun deposunda kalır.

## Yeni paket veya içerik güncellemesi

1. `store/paintings/` altına kimliğiyle adlandırılmış .pcolor dosyalarını ekleyin. Kimlikleri yeniden kullanmayın.
2. `store/catalog.json`, `titles.json` ve `translations.json` dosyalarını güncelleyin. Önizlemeleri `store/previews/<paket-kimliği>/` altında saklayın. Eski istemciler yalnızca uygulamayla gelen önizlemeleri gösterir.
3. `store/manifest.json` içinde kategori sırasını ve paketin resim listesini güncelleyin. Yeni paketleri sürüm 1 ile başlatın. Değişen arşiv için sürümü artırın.
4. Aşağıdaki komutla dosya adını, boyutunu ve özetini hesaplatın. Python, NumPy, Pillow ve oyun deposunun kaynak kodu gerekir. Komut çıktılarını değil, yalnızca doğrulanmış `store/` değişikliklerini gönderin.

```bash
PYTHONPATH=../Pixel_Color_Game/src SERIAL=1 python3 tools/release.py prepare
```

## Yayın

`main` üzerindeki içerik değişiklikleri Publish store işini başlatır. İş, uygulamanın sabitlenmiş bir sürümüyle paketleri ve imza denetimini sınar. Eski bir ZIP aynı adla değiştirilemez. Geçici bir veritabanında tüm paketler indirilip kurulur ve sürüm yükseltme yolu sınanır. Bu adımlardan biri başarısızsa katalog yayımlanmaz.

Katalog için 32 baytlık Ed25519 tohumu bu deponun Actions Secrets ayarlarında `CATALOG_SIGNING_KEY` olarak 64 onaltılık karakter halinde bulunmalıdır. Anahtarı dosyalara, komut geçmişine veya çıktılara yazmayın. Mevcut anahtarı değiştirmeyin. İlk kurulumda açık anahtarı doğrulayıp oyuna sabitleyin. Özel anahtar yoksa yalnızca ZIP paketleri yayımlanır.

Anahtarı ekledikten sonra **Actions → Publish store → Run workflow** seçin. Başarılı bir yayın `content-index` sürümüne katalog, imza ve açık doğrulama anahtarını yükler. Seri numarası iş akışının çalıştırma numarasıdır. Yeni bir yayın için eski çalıştırmayı tekrar denemek yerine yeni bir çalıştırma başlatın.
