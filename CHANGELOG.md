# Değişiklik günlüğü

Sürüm numarası tek kaynaktan gelir: `config/constants.py` → `APP_VERSION`.

## 1.2.2 — 2026-12-25

### Düzeltmeler
- **MP4 seçiliyken bazı videolar MKV iniyordu** (YouTube 4K ve Shorts, X videoları). 1.2.1'de eklenen
  "mp4/mkv" ayarından kaynaklanıyordu; MP4 seçince artık her zaman MP4 iniyor.
- **YouTube motoru kendini güncelledikten sonra bozuluyordu.** yt-dlp güncelleniyor ama birlikte çalıştığı
  çözücü (yt-dlp-ejs) eski kalıyordu. Artık ikisi birlikte kuruluyor; uyumsuz ya da gömülü olandan eski
  paket kullanılmıyor ve kendiliğinden onarılıyor.
- **X (Twitter) fotoğrafları inmiyordu.** X, kullanılan adresi kapattı; fotoğraflar artık videolarla aynı
  yoldan alınıyor.
- İndirme sürerken uygulama kapatılınca oluşabilen çökme giderildi.
- Fotoğraf kartlarında "SES · IMAGE" yerine "FOTOĞRAF · JPG" yazıyor; menüdeki "Medya Kütüphanesi" kesilmiyor.

### İyileştirmeler
- Pencere belirgin şekilde daha hızlı açılıyor; sayfalar yalnızca açıldığında yükleniyor.
- İndirme bitince arayüz donmuyor, kütüphanede bulunduğunuz sayfa ve kaydırma korunuyor.
- Kütüphane ve geçmiş aramasında yazarken takılma giderildi.
- Giriş isteyen bağlantılarda **Tarayıcı Oturumuyla Dene** düğmesi (Instagram hariç).
- yt-dlp 2026.12.12, yt-dlp-ejs 0.9.0.

## 1.2.1 — 2026-12-06

### Düzeltmeler
- **YouTube videoları "En iyi kalite"de hep 360p iniyordu.** Biçim sıralamasında h264/m4a codec tercihi
  çözünürlüğün önüne geçiyordu; YouTube'un sesli tek parça 360p biçimi (18) her seferinde seçiliyordu.
  Uzun videolarda fark çok belirgindi. Artık çözünürlük her zaman ilk ölçüt; codec tercihi yalnızca
  aynı çözünürlükteki biçimler arasında belirleyici. Sorun 1.0.0'dan beri vardı.
- yt-dlp 2026.11.23'e yükseltildi: YouTube'un yeni oynatıcısında (05692067) JS doğrulaması
  ("n challenge") çözülemiyordu.
- Premiere modu en yüksek çözünürlüklü H.264 akışını seçiyor; dönüşüm uzun videolarda da yeniden
  kodlama yerine saniyeler süren kopyalama oluyor (H.264 yoksa en iyi akış inip dönüştürülür).
- Seçilen akışlar MP4/WebM kabına sığmazsa indirme hata vermek yerine MKV'ye düşüyor.
- Günlüğe indirilen biçim yazılıyor (ör. `137+140 (1080p avc1…)`); hata raporlarında görünür.

## 1.2.0 — 2026-11-23

Akıllı bağlantı çözücü ve kararlılık sürümü.

### Yeni
- **Instagram fotoğraf gönderileri ve carousel'ler iniyor** (çerezsiz, tam çözünürlük). yt-dlp
  "video yok" dediğinde aynı istek `ignore_no_formats_error` ile tekrarlanıp görseller alınıyor.
- **X fotoğrafları ve karışık (fotoğraf + video) tweet'ler** iniyor; fotoğraflar orijinal kalitede.
- Galeri öğeleri süresi dolan CDN adresleri yerine `gönderi#mediadock-item=N` olarak saklanıyor; sırada
  bekleyen ya da yeniden başlatmadan sonra devam eden indirmeler de çalışıyor.
- Toplu eklenen carousel bağlantıları kendiliğinden öğelerine bölünüyor.
- Ana sayfa: "2 fotoğraf + 1 video" özeti, **Hepsini İndir** ve **Seçerek İndir**.
- **Hızlı İndirme** ayarı: yapıştırınca algıla ve hemen indir.
- **Sistem tepsisine küçültme** ayarı; tepsi menüsü (Aç / Çıkış).
- Güncelleme penceresinde **Bu Sürümü Atla**.
- Instagram için ayrı, varsayılan kapalı çerez izni (hikaye / özel hesap için).
- YouTube için JavaScript çalıştırıcısı (Deno) pakete ekleniyor; yoksa sistemdeki deno/node/bun kullanılıyor.

### Düzeltmeler
- **Premiere Pro optimizasyonu her seferinde başarısız oluyordu** (var olmayan `convert_for_premiere`
  çağrılıyordu). Dönüşüm başarısız olursa artık orijinal dosya korunuyor.
- **Güncelleme ilerleme çubuğu çizilmiyordu** (tema yerine QFrame veriliyordu; her karede hata).
- "Açılışta güncellemeleri denetle" ayarı hiç okunmuyordu; Ayarlar'a anahtar olarak eklendi.
- İndirme bittikten sonra "Kapat" güncellemenin kendiliğinden uygulanmasını durdurmuyordu.
- Kapanışta arka planda iş varken Qt `abort()` (0xc0000409) ile çökme önlendi.
- Geçmiş sayfası sayfalandı (40 kayıt/sayfa); binlerce kayıtta GDI çökmesi önlendi.
- "Bitenleri Temizle" başarısız indirmeleri de kaldırıyor.
- "Klasörde göster" arayüzü dondurmuyor.
- Güncelleme: dosya karşılaştırması da iptal edilebiliyor; her deneme ayrı geçici klasör; kurulum dosyası
  `.part` ile indirilip boyutu doğrulanıyor.
- Kurulum `.mediadock-manifest.json` içeriyor; ilk delta güncellemede eski dosyalar da temizleniyor.
- Delta güncellemeden sonra Windows "Uygulamalar" listesindeki sürüm güncelleniyor; kaldırma delta ile
  eklenen dosyaları da siliyor.
- `crash.log` her oturumun başına sürüm ve saat yazıyor.

### Testler
- 58 test (önceki 37). Yeni: sahada patlamış hataların regresyon testleri, akıllı çözücü testleri.

## 1.1.4 — 2026-11-06

- **Canlı Güncelleme Testi:** v1.1.3 üzerinden otomatik güncelleme akışını doğrulamak için yayınlanan test sürümü.

## 1.1.3 — 2026-11-06

- **"Güncellemeleri Denetle" düğmesi sessiz kalıyordu.** Denetim sonucu, arka plan iş parçacığında çalışan bir kapanış fonksiyonuna bağlanmıştı; güncelleme penceresi ana iş parçacığında açılmıyordu. Sonuç artık pencere sınıflarının yöntemlerine bağlanıyor (`ui/settings_page.py`, `ui/main_window.py`). Windows'ta elle denenmedi.

## 1.1.2 — 2026-11-06

Güvenlik ve dayanıklılık sürümü.

### Güvenlik
- **PowerShell komut enjeksiyonu düzeltildi.** "Klasörde göster", dosya yolunu doğrudan PowerShell betiğine gömüyordu; dosya adı video başlığından geldiği için `'`, `;`, `$` içeren bir başlık komut çalıştırabilirdi (ayrıca `Don't Stop.mp4` gibi normal adlar bu özelliği bozuyordu). Yol artık ortam değişkeniyle iletiliyor. Masaüstü kısayolu oluşturma da aynı şekilde düzeltildi.
- **"Aç" yalnızca medya dosyalarını açıyor.** `.exe`, `.bat`, `.lnk` gibi uzantılar varsayılan uygulamayla çalıştırılmıyor, klasörde gösteriliyor.
- **Güncelleme adresleri doğrulanıyor:** indirme adresleri `https` olmalı ve GitHub alan adlarından (veya güncelleme kaynağıyla aynı sunucudan) gelmeli; depo adı `sahip/depo` biçiminde doğrulanıyor.
- **yt-dlp paketi:** yalnızca `files.pythonhosted.org` adresinden, SHA-256 özeti zorunlu; açılmış boyut sınırı (200 MB) eklendi.

### Dayanıklılık
- Kütüphane taraması sırasında bir dosya silinirse tüm tarama çökmüyor, o dosya atlanıyor.
- Yarım kalan küçük resim indirmeleri (`tmp_*.dat`) açılışta temizleniyor.

### Değişiklikler
- Instagram görsel gönderileri için hata mesajı netleştirildi: yt-dlp Instagram görsellerini desteklemiyor, motoru güncellemek çözmez.
- Yeni testler (`tests/test_security.py`); toplam 37 test.
- `.gitignore`: `data/` ve `assets/thumbnails/` (kullanıcı verisi) depo dışında tutuluyor.
- README baştan yazıldı; `docs/DEVIR_NOTU.md` eklendi.

## 1.1.1 — 2026-11-06

- **Instagram "No video formats found" hatası yanlış yorumlanıyordu.** yt-dlp bu ifadeyi motor güncel olsa da içerikte video yoksa (görsel gönderi) üretir. Artık motor bozuk sayılmıyor ve gereksiz arka plan yt-dlp güncellemesi tetiklenmiyor.
- yt-dlp sürümü son 10 gün içindeyse "motor güncel değil" uyarısı verilmiyor.
- Ana sayfadaki hata kartına **"Ayrıntıları Kopyala"** düğmesi (sürüm, motor ve son günlük satırları).

## 1.1.0 ve öncesi

Önceki oturumlarda hazırlanan ve 1.1.0'da yer alan değişiklikler (ayrıntı `docs/DEVIR_NOTU.md` içinde):

- **Delta güncelleme** (`core/delta_update.py`): yalnızca değişen dosyalar HTTP Range ile indirilir, SHA-256 ile doğrulanır, hata olursa geri alınır. Delta mümkün değilse tam kurulum (`/SILENT`) yedek yoludur.
- **Doğrulama:** kurulum dosyası ve manifest `sha256sums.txt` ile doğrulanır; uyuşmazlıkta dosya silinir.
- **Tek sürüm kaynağı** (`config/constants.py`); `version_info.txt` ve kurulum sürümü build sırasında üretilir.
- **Release otomasyonu:** `tools/make_release_assets.py` ve `.github/workflows/release.yml` (test → derleme → release).
- **Hata izi:** `sys.excepthook`, thread hook'u, `faulthandler` (`crash.log`); Ayarlar'da "Günlüğü Aç" ve "Hata Raporunu Kopyala".
- **FFmpeg:** sistemdeki ffmpeg'in gömülü olandan önce seçilmesi hatası düzeltildi; pakette tek kopya.
- **Paket boyutu:** PyInstaller'da kullanılmayan Qt modülleri ve dosyaları ayıklandı.
- **Güncelleme deposu adı** tek sabitten (`DEFAULT_UPDATE_REPO`) okunuyor.
- Testler ve CI eklendi.
