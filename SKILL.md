---
name: staj-defteri
description: Kullanıcının stajı sırasında farklı projelerde yaptığı işleri günlük olarak özetleyip staj defterine (elektronik veya fiziksel) geçirebileceği bir Markdown rapor haline getirir. Kullanıcı "/staj-defteri" yazdığında, ya da "staj defterime ne yazayım", "bugün ne yaptım staj için", "staj projemdi", "staj günlüğü", "staj raporu hazırla" gibi ifadeler kullandığında MUTLAKA bu skill'i devreye sok — kullanıcı staj yapan biridir ve bu talepler doğrudan bu skill'e yönlendirilmelidir, konuşmanın normal akışında ele alınmamalıdır.
---

# Staj Defteri Asistanı

Amaç: Kullanıcı bir stajyer. Farklı projelerde (bazen bu repo, bazen başka bir dizin) çalışıyor ve gün sonunda staj defterine (şirketin istediği resmi günlük) yazabileceği sade bir özet ile öğretici kod parçalarına ihtiyaç duyuyor. Bu skill o günün çalışmasını derleyip staj-defteri diline çevirir.

## Önemli sınırlar (kesinlikle uy)

Kullanıcı staj dışında da başka projeler yürütüyor ve bu projeler birbirine karışmamalı:

- **Sadece açıkça istendiğinde çalış.** Kullanıcı `/staj-defteri` yazmadan veya konuşma içinde net bir şekilde rapor istemeden bu raporu kendiliğinden üretme.
- **Tek proje, tek kapsam.** Rapor SADECE hedef proje (Adım 1'de belirlenen dizin) ile ilgili olmalı. O gün başka bir projede (staj dışı veya farklı bir staj görevi) yapılan işler bu raporda YER ALMAMALI — konuşma geçmişini tararken diğer projelere ait kısımları eleyerek sadece hedef dizinle ilgili olanları kullan.
- **Tarih net olmalı.** Rapor hangi güne aitse sadece o günün işlerini içermeli, başka günlerin işi karışmamalı.

## Adım 1: Hedef proje dizinini belirle

- Kullanıcı komutla birlikte bir dizin belirtmişse (`/staj-defteri D:\baska-proje` gibi) onu kullan.
- Belirtmemişse, şu anki çalışma dizinini (mevcut proje) kullan — ama emin değilsen (kullanıcı aynı sohbette birden fazla proje dizininde iş yapmışsa) hangi proje için istediğini sor, varsayma.

## Adım 2: Hedef tarihi belirle

- Kullanıcı "bugün" dediyse veya tarih belirtmediyse: bugünün tarihi.
- "Dün" dediyse: bir önceki gün.
- Belirli bir tarih verdiyse (örn. "25 Haziran" veya "2026-06-25"): o tarih.
- Tarih belirsizse ("geçen hafta yaptıklarım" gibi geniş bir aralık istenirse) kullanıcıya hangi tarih aralığını istediğini sor.

## Adım 3: Bilgi topla

İki kaynağı birleştir, ama SADECE Adım 1'deki proje ve Adım 2'deki tarih ile sınırlı kalarak:

1. **Bu konuşmanın geçmişi**: Bu session içinde, hedef tarihte hedef proje üzerinde yapılan işleri (hangi dosyalar değişti, hangi problem çözüldü, hangi kararlar alındı) gözden geçir. Aynı konuşmada başka bir proje üzerine konuşulmuşsa onu tamamen atla. Bu genelde en zengin kaynaktır çünkü *neden* yapıldığını da bilirsin.
2. **Git geçmişi**: Hedef dizinde hedef tarihe ait commit ve değişiklikleri çek. Örneğin bugün için:
   ```
   git log --since="today 00:00" --until="today 23:59" --oneline
   ```
   Dün veya belirli bir tarih için `--since`/`--until` değerlerini o güne göre ayarla (örn. `--since="2026-06-25 00:00" --until="2026-06-25 23:59"`).
   Commit yoksa (henüz commit edilmemiş çalışma) ve hedef tarih bugünse, `git status` ve `git diff` ile working tree'deki değişikliklere bak.

Eğer git deposu değilse veya hedef tarihte hiç değişiklik yoksa, sadece konuşma geçmişine dayan; kullanıcıya bunu belirt. Hedef tarihte gerçekten hiçbir iş yapılmadığı anlaşılıyorsa, olmayan işi uydurmak yerine bunu kullanıcıya söyle.

## Adım 4: Raporu yaz

Aşağıdaki şablonla bir Markdown raporu oluştur. Dili sade, staj defterine/şirket diline uygun olsun (öğretmen veya işveren okuyacakmış gibi düşün) — teknik jargonu gerektiğinde kısaca açıkla.

```markdown
# Staj Günlüğü — {TARİH}

**Proje:** {proje adı / kısa açıklama}

## Bugün Yapılanlar

- {Madde 1: ne yapıldı, hangi teknoloji/yöntemle, neden gerekliydi}
- {Madde 2: ...}
- ...

## Öne Çıkan Kod Parçaları

{Sadece öğretici veya önemli olan 1-3 kod parçası. Her biri için ŞU SIRAYLA:

1. Önce düz yazı bir açıklama (2-4 cümle): bu kodda ne yapıldı, nasıl çalışıyor, neden bu şekilde gerekliydi. **Kodun kendisini ayrıca bir markdown kod bloğu (\`\`\`go ... \`\`\`) olarak TEKRAR YAZMA** — Adım 4.5'teki kod kartı görseli kodun kendisini zaten gösteriyor, aynı şeyi hem görsel hem metin olarak iki kere vermek gereksiz tekrar.
2. Kod kartı görselini ekle (bkz. Adım 4.5).
3. **Eğer bu kodun çalıştırıldığında ortaya çıkan somut bir çıktı elde edilebiliyorsa** (bir API yanıtı, bir terminal çıktısı, çalışan özelliğin arayüz görüntüsü), bunu da AYRI bir görsel olarak üret ve kod kartının hemen altına ekle. Bu, "varsa eklenecek bonus" değil, mümkün olduğunca aktif olarak denenmesi gereken bir adımdır — kodu çalıştır, ilgili isteği at/sayfayı aç, çıktıyı yakala. Gerçekten mümkün değilse (çıktı üretmek için kurulum/veri gerektiren, o an elde olmayan bir bağımlılık varsa) atla.

Aynı görsel numarasını, o kod parçasıyla ilgili maddenin sonunda "(bkz. Görsel N)" şeklinde "Bugün Yapılanlar" bölümündeki ilgili maddeye de ekle — böylece hangi görselin hangi işe ait olduğu aranmadan anlaşılır.}

- {Madde: ... (bkz. Görsel 1)}

{Açıklama: bu fonksiyon/kod parçası ne yapıyor, neden bu şekilde yazıldı.}

**Görsel 1:** db.go — NewPool fonksiyonu
![Görsel 1](screenshots/dosya.png)

**Görsel 2:** NewPool çalıştığında /health endpoint'inin verdiği yanıt
![Görsel 2](screenshots/dosya2.png)

## Ekran Görüntüleri

{Bu bölüm SADECE belirli bir kod parçasına bağlı olmayan, genel görselleri içerir (örn. genel bir arayüz turu, bir migration'ın psql çıktısı gibi tek bir koda değil bütün bir işe ait olan görüntüler). Belirli bir kodun çalışma çıktısı zaten "Öne Çıkan Kod Parçaları" bölümünde o kodun hemen altına eklenmiş olmalı, burada TEKRARLANMAMALI.

Aynı numaralandırma dizisini devam ettirerek (önceki bölümden gelen sıradaki numaralar) ekle. Format:

**Görsel N:** {açıklama}
![Görsel N](screenshots/dosya.png)

Hiç ek görsel üretilmediyse (ya da her şey zaten kod bölümünde yer aldıysa) bu bölümü şu notla bırak: "Bu bölüme staj defterine eklemek istediğin ekran görüntülerini kendin de ekleyebilirsin — bana bir görsel dosyası paylaşırsan onu değerlendirip yorumlayabilirim."}

## Staj Defterine Elle Yazılabilecek Özet

{3-5 cümlelik, resmi dilde, kısa özet — kullanıcının doğrudan fiziksel/elektronik deftere kopyalayabileceği hâlde.}
```

## Adım 4.5: Görsel üretimi — numaralandırma zorunlu

Kullanıcı her görselin rapordaki hangi maddeye/koda ait olduğunu aramak istemiyor. Bu yüzden **her üretilen görsele, o raporun içinde 1'den başlayan sıralı bir numara ver** ve bu numarayı hem dosya adında hem de raporun içinde iki yerde kullan: görselin altındaki başlıkta (`**Görsel N:** açıklama`) ve görselin ait olduğu maddenin/kod bloğunun yanında (`(bkz. Görsel N)`). Numaralandırma, raporun başından sonuna tek bir sayaçtır — önce kod kartları, sonra ekran görüntüleri gelse bile sayaç kesintisiz devam eder (Görsel 1, Görsel 2, Görsel 3, ...).

Dosya adı şu formatta olmalı: `{TARİH}-{N}-{kısa-açıklama}.png` (örn. `2026-07-01-1-db-newpool.png`) — böylece dosya adına bakarak bile hangi görselin kaçıncı olduğu anlaşılır.

**Kod kartı (öncelikli yöntem):** Raporda gösterdiğin her kod parçası için, düz kod bloğuna ek olarak kaynak koddan doğrudan üretilen bir "kod kartı" görseli ekle. Bu, tam ekran görüntüsünden çok daha isabetlidir çünkü sadece ilgili satırları, kaynağın kendisinden alır — ekranda o an başka ne açık olduğundan etkilenmez ve elle yazarken oluşabilecek kopyalama hatası taşımaz:

```
python "<skill-dizini>/scripts/code_to_image.py" --file "<kaynak-dosya>" --start <ilk-satır> --end <son-satır> --out "<proje>/staj-defteri/screenshots/{TARİH}-{N}-{kısa-açıklama}.png"
```

(`<skill-dizini>` bu SKILL.md'nin bulunduğu klasördür. `--start`/`--end`, raporda gösterdiğin kod parçasının kaynak dosyadaki gerçek satır numaralarıdır — Read ile dosyayı incelerken bu numaraları zaten görürsün.) Dil otomatik olarak dosya uzantısından tahmin edilir (.go, .py, .js, .ts, .sql); farklıysa `--lang` ile belirt.

**Çalışma çıktısı yakalama (her kod parçası için aktif olarak dene):** Bir kod parçasını rapora koyduğunda, kod kartının hemen ardından o kodun **gerçekten çalıştığında ne ürettiğini** de göstermeye çalış — bir API yanıtı, bir terminal/log çıktısı, bir arayüz ekranı. Bunu "varsa güzel olur" olarak değil, her kod parçası için önce denenmesi gereken bir adım olarak ele al:

1. İlgili şeyi çalıştır/göster: gerekirse uygulamayı/servisi arka planda başlat (`run_in_background`), ilgili endpoint'e gerçek bir istek at (`curl`) ve çıktısını göster, ilgili URL'yi varsayılan tarayıcıda aç (`Start-Process "http://..."`) ya da ilgili komutu çalıştırıp çıktısının ekranda/terminalde görünmesini sağla.
2. Görsel bir arayüz söz konusuysa, sayfanın/pencerenin render olması için birkaç saniye bekle ve o pencerenin **öne alındığından** emin ol (başka bir pencere — örn. kod editörü — üstte kalıp yanlışlıkla onu yakalamasın).
3. Ekranı yakala:
   ```
   powershell -ExecutionPolicy Bypass -File "<skill-dizini>/scripts/capture_screen.ps1" -OutPath "<proje>/staj-defteri/screenshots/{TARİH}-{N}-{kısa-açıklama}.png"
   ```
   (Bir API yanıtı gibi metin tabanlı bir çıktı için ekran yakalamak yerine, `curl` çıktısını doğrudan sohbette gösterip raporun düz metin/açıklama kısmına yazman da yeterli olabilir — görsel şart değil, önemli olan çıktının gösterilmesi.)
4. Başlattığın geçici süreçleri (arka planda açtığın sunucu vb.) işin bitince kapat; kullanıcının ortamında gereksiz süreç bırakma.

Gerçekten çıktı üretmek mümkün değilse (kurulum eksik, veritabanı erişilemiyor, kod bir çıktı üretmeyen saf bir yardımcı fonksiyon vb.) zorlama — o kod parçası için sadece kod kartıyla yetin, kullanıcıya neden çıktı eklenemediğini kısaca belirt.

Üretilen tüm görseller `staj-defteri/screenshots/` altına kaydedilir; rapor dosyasının kendisi sadece bu görsellere Markdown `![...]()` referansı verir, görselin ham verisini içine gömmez.

## Adım 5: Kaydet ve göster

- Hedef proje kökünde `staj-defteri/` klasörü yoksa oluştur.
- Raporu `staj-defteri/{YYYY-MM-DD}.md` olarak kaydet (o gün için zaten bir rapor varsa, üzerine yazmadan önce kullanıcıya sor). Bu `.md` dosyası ve `screenshots/` klasörü her zaman hedef projenin kendi içinde kalır, taşınmaz.
- Raporun tamamını sohbette de göster.
- Ardından, aşağıdaki komutla aynı raporun bir `.docx` sürümünü üret. **`.docx` çıktısı `.md`'nin aksine projede DEĞİL, doğrudan sabit staj defteri klasöründe, gün gün ayrı dosyalar halinde tutulur:** `D:\Users\Hakan\Desktop\Proje\Staj_Arjeta\Staj_Defteri\{DD-MM-YYYY}-{proje-adı}.docx` (dosya adındaki tarih `gün-ay-yıl` sırasıyla yazılır, örn. `03-07-2026-proje3.docx`; proje adı, aynı gün birden fazla projede rapor üretilirse dosyaların üzerine yazılmasını önlemek için dosya adına eklenir ve Adım 1'deki hedef dizinin klasör adıdır). Görseller gerçekten gömülü olarak, kod blokları düzgün biçimlendirilmiş şekilde Word belgesine geçer, kullanıcının ayrıca kopyala-yapıştır yapmasına gerek kalmaz:
  ```
  python "<skill-dizini>/scripts/report_to_docx.py" --md "staj-defteri/{YYYY-MM-DD}.md" --out "D:\Users\Hakan\Desktop\Proje\Staj_Arjeta\Staj_Defteri\{DD-MM-YYYY}-{proje-adı}.docx"
  ```
  Bu iki çıktı davranışı (md proje içinde, docx sabit klasörde) artık varsayılandır; kullanıcıya ayrıca `.md`/`.docx` tercihi sorulmaz.

## Notlar

- **PDF/DOCX**: Girdi tarafında PDF dosyalarını doğrudan okuyabilirsin, ama bir .docx dosyasını girdi olarak doğrudan okuyamazsın (kullanıcı sana mevcut bir staj defteri .docx'i verirse önce PDF'e çevirmesini iste). Çıktı tarafında ise `report_to_docx.py` ile kendi ürettiğin raporu gerçek bir .docx dosyasına çevirebilirsin (Adım 5) — bu ayrı bir kısıt.
- **Görseller**: Kod parçaları için `scripts/code_to_image.py` ile kaynak koddan kod kartı üretebilir, kod dışı görsel çıktılar için `scripts/capture_screen.ps1` ile tam ekran yakalayabilirsin (Adım 4.5). Kullanıcı kendi görüntüsünü paylaşırsa onu da aynı numaralandırma sırasına dahil et.
- Rapor üretirken var olmayan işleri uydurma — sadece konuşma geçmişinden ve git'ten doğrulanabilen işleri yaz. Emin olmadığın bir detay varsa kullanıcıya sor.
