# staj-defteri

Bir Claude Code **skill**'i: staj yaptığın bir günün konuşma geçmişini ve git commit'lerini alır, şirketine teslim edebileceğin, kod kartı görselleri ve canlı arayüz ekran görüntüleriyle desteklenmiş bir **staj günlüğü** raporuna (Markdown + Word) çevirir.

Kod incelemesi yapıp "bugün ne yaptın" diye özetlemek yerine; o günkü konuşmanı ve `git log`'unu okur, hangi dosyaların neden değiştiğini anlar, öğretici kod parçalarını kaynağından render ederek görselleştirir ve hepsini tek bir `.docx` dosyasında birleştirir.

## Neden var

Stajyerler genelde gün sonunda "bugün ne yaptım" diye düşünüp staj defterine birkaç cümle yazar — ama teknik detay ve görsel kanıt eksik kalır. Bu skill, zaten Claude Code ile geçirdiğin çalışma oturumunu (dosya değişiklikleri, hata ayıklama süreci, alınan kararlar) kaybetmeden, düzenli ve öğretici bir günlüğe dönüştürür.

## Özellikler

- **Çift kaynaktan derleme**: hem o session'daki konuşma geçmişini (neden yapıldığını bilir) hem de `git log` çıktısını (ne değiştiğini bilir) birleştirir.
- **Kod kartı görselleri**: ekran görüntüsü almak yerine, gösterilen kod parçasını doğrudan kaynak dosyadan alıp syntax-renkli bir "kod kartı" PNG'i olarak render eder — editörde o an başka ne açık olduğundan etkilenmez, kopyalama hatası taşımaz.
- **Canlı çıktı yakalama**: bir kod parçasının çalıştırıldığında ürettiği gerçek çıktıyı (API yanıtı, terminal çıktısı, çalışan arayüz) aktif olarak yakalamaya çalışır.
- **Sıralı, aranabilir görsel numaralandırma**: her görsel `Görsel N` olarak hem dosya adında hem raporun içinde iki yerde (ilgili madde + görsel başlığı) numaralandırılır.
- **Gerçek `.docx` çıktısı**: görseller gömülü, kod blokları biçimlendirilmiş, doğrudan staj defterine kopyalanabilir Word belgesi üretir — kullanıcı elle kopyala-yapıştır yapmaz.
- **Çoklu proje farkındalığı**: aynı konuşmada birden fazla proje üzerinde çalışılmışsa, rapor sadece hedeflenen projeyle ilgili işleri içerir.

## Nasıl çalışır

```
1. Hedef proje dizinini ve tarihi belirle
2. Konuşma geçmişi + git log'dan o güne ait işleri topla
3. Markdown raporu yaz (Bugün Yapılanlar / Öne Çıkan Kod Parçaları / Ekran Görüntüleri / Elle Yazılabilecek Özet)
4. Her kod parçası için code_to_image.py ile kod kartı üret
5. Mümkünse ilgili özelliği çalıştırıp çıktısını capture_screen.ps1 ile yakala
6. report_to_docx.py ile Markdown'ı gömülü görselli bir .docx'e çevir
```

Detaylı akış ve kurallar için [SKILL.md](SKILL.md) dosyasına bakabilirsin.

## Örnek çıktı

**Kod kartı** — `code_to_image.py` bir Go dosyasının belirli satır aralığını doğrudan kaynaktan alıp böyle bir görsele çeviriyor:

![Kod kartı örneği](examples/example-code-card.png)

Aynı yöntem TypeScript/Vue bileşenleri için de çalışıyor:

![Kod kartı örneği 2](examples/example-code-card-2.png)

**Canlı arayüz görüntüsü** — bir özelliğin gerçekten çalışırken nasıl göründüğünü belgelemek için:

![Canlı arayüz örneği](examples/example-live-ui.png)

Bu üç görsel, gerçek bir staj günlüğü raporundan alınmıştır; skill'in ürettiği tam rapor örneği için bkz. [SKILL.md](SKILL.md) içindeki şablon.

## Gereksinimler

- **Python 3** + [`Pillow`](https://pypi.org/project/Pillow/) (kod kartı render için)
- **Python 3** + [`python-docx`](https://pypi.org/project/python-docx/) (`.docx` üretimi için)
- **Windows PowerShell** (tam ekran yakalama için — `capture_screen.ps1`)
- Bir Claude Code ortamı (Bash/PowerShell, Read, Write araçlarına erişim)

```bash
pip install Pillow python-docx
```

## Kurulum

Bu klasörü `~/.claude/skills/staj-defteri/` altına yerleştir (veya bu repoyu doğrudan oraya klonla). Claude Code, `SKILL.md` içindeki tetikleyici ifadeleri (`/staj-defteri`, "staj defterime ne yazayım", "staj günlüğü" vb.) otomatik olarak tanır.

```bash
git clone https://github.com/HakaniOzdogan/staj-defteri-skill.git ~/.claude/skills/staj-defteri
```

## Kullanım

Bir proje dizininde çalışırken:

```
/staj-defteri
/staj-defteri dün
/staj-defteri 2026-06-25
/staj-defteri D:\baska-proje
```

veya doğal dille: *"bugün staj defterime ne yazayım"*, *"staj günlüğü hazırla"*.

Çıktı:
- `staj-defteri/{YYYY-MM-DD}.md` + `staj-defteri/screenshots/` → hedef projenin içinde
- `{DD-MM-YYYY}-{proje-adı}.docx` → sabit bir staj defteri klasöründe (bkz. SKILL.md, Adım 5)

## Dosya yapısı

```
staj-defteri/
├── SKILL.md                     # Skill'in tam talimat seti
├── scripts/
│   ├── code_to_image.py         # Kaynak koddan syntax-renkli kod kartı üretir
│   ├── capture_screen.ps1       # Tam ekran görüntüsü yakalar
│   └── report_to_docx.py        # Markdown raporu gömülü görselli .docx'e çevirir
└── examples/                    # Bu README'deki örnek görseller
```

## Lisans

Kişisel kullanım için hazırlanmıştır.
