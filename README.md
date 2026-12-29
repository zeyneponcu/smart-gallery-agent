LLM Tabanlı Akıllı Galeri Yönetim Ajanı
Yapay zekâ destekli, yerel çalışan kişisel fotoğraf yönetim uyguLLM Tabanlı Akıllı Galeri Yönetim Ajanı
Yapay zekâ destekli, yerel çalışan kişisel fotoğraf yönetim uygulaması. Kullanıcıların fotoğraf arşivlerini otomatik analiz etmesini, doğal dil komutlarıyla arama yapmasını ve albümler üzerinden düzenlemesini sağlar.
Proje Hakkında
Telefonlarımızda ve bilgisayarlarımızda zamanla binlerce fotoğraf birikiyor. Aradan zaman geçtikçe belirli bir fotoğrafı bulmak, özellikle de dosya adını hatırlamıyorsak, oldukça zorlaşabiliyor.

Akıllı Galeri Yönetim Ajanı, bu sorunu çözmek için geliştirilen yapay zekâ destekli bir fotoğraf yönetim uygulamasıdır. Fotoğraf arşivinizi inceleyerek görsellerin içeriğini tanır, onları kategorilere ayırır ve etiketler. Böylece aradığınız fotoğrafı bulmak için klasörleri tek tek gezmek yerine, günlük konuşma dilinde isteğinizi yazabilirsiniz. Örneğin, "Geçen yaz çektiğim deniz fotoğraflarını bul."

Ayrıca fotoğraflarınızı albümlerde toplayabilir, görüntüleyebilir ve toplu olarak yönetebilirsiniz. Uygulama fotoğraflarınızı kendi cihazınızda işler; orijinal dosyalarınızı başka bir yere yüklemenizi gerektirmez.
Temel Özellikler
•	Klasör tarama: Seçilen yerel klasörlerdeki JPG, JPEG, PNG ve WEBP uzantılı görsellerin taranması.
•	Görsel analizi: Gemma 3 4B modeliyle fotoğrafların içeriklerinin analiz edilmesi ve açıklama oluşturulması.
•	Otomatik kategorilendirme: Görsellerin içeriklerine göre ana kategorilere ayrılması.
•	Etiket oluşturma: Görsellerdeki nesne, sahne, etkinlik ve renk gibi bilgilerin analiz edilerek etiketlenmesi.
•	Metaveri yönetimi: Dosya adı, boyut, çözünürlük ve EXIF üzerinden elde edilebilen çekim tarihi gibi bilgilerin saklanması.
•	Doğal dilde arama: Qwen3 4B modeliyle Türkçe arama ifadelerinin yapılandırılmış filtrelere dönüştürülmesi.
•	Gelişmiş filtreleme: Kategori, etiket ve çekim tarihine göre fotoğraf aranması.
•	Albüm yönetimi: Albüm oluşturma, görüntüleme, güncelleme ve silme işlemleri.
•	Toplu işlemler: Birden fazla fotoğrafın seçilerek kopyalama ve silme işlemlerinin uygulanması.
Teknoloji Yığını
Teknoloji	Kullanım amacı
Python 3.11.9	Uygulama geliştirme dili
Streamlit 1.67.0	Kullanıcı arayüzü
SQLite 3.45.1	Yerel veritabanı
Ollama 0.40.19	Yerel yapay zekâ modellerinin çalıştırılması
Gemma 3 4B	Görsel içerik analizi
Qwen3 4B	Doğal dil sorgularının yorumlanması
Pytest	Otomatik testler
Sistem Mimarisi
Uygulama, fotoğraf tarama, analiz, veritabanı yönetimi, arama ve kullanıcı arayüzü bileşenlerine ayrılmış modüler bir yapıda geliştirilmiştir.
1. Fotoğraf Tarama
image_scanner.py, seçilen klasörlerdeki desteklenen görsel dosyalarını tespit eder. Dosya bilgileri ve erişilebilen EXIF metaverileri alınarak veritabanına kaydedilir. Aynı dosya yolunun tekrar kaydedilmesi engellenir.
2. Yapay Zekâ Destekli Görsel Analizi
image_analyzer.py ve ollama_client.py, Gemma 3 4B modeliyle iletişim kurar. Görsel analizinden elde edilen açıklama, sahne, kategori ve etiket bilgileri yapılandırılarak veritabanına aktarılır.
3. Doğal Dil Sorgularının Yorumlanması
query_interpreter.py, Qwen3 4B modelini kullanarak kullanıcının doğal dilde yazdığı arama isteğini yorumlar. Model yanıtı query_parser.py aracılığıyla doğrulanır ve kategori, etiket ve tarih gibi yapılandırılmış filtrelere dönüştürülür.
4. Veritabanı ve Arama
SQLite, fotoğraf kayıtlarını, analiz sonuçlarını, kategorileri, etiketleri ve albüm ilişkilerini saklar. Arama işlemleri oluşturulan filtreler üzerinden gerçekleştirilir.
5. Kullanıcı Arayüzü
Streamlit ile geliştirilen arayüz üzerinden klasör seçimi, fotoğraf tarama, analiz başlatma, galeri görüntüleme, doğal dilde arama, albüm yönetimi ve fotoğraf işlemleri gerçekleştirilir.
Kurulum
Gereksinimler
•	Python 3.11 veya üzeri
•	Ollama
•	Gemma 3 4B ve Qwen3 4B modellerini çalıştırmaya yeterli donanım
•	Git
1. Depoyu klonlayın
git clone <REPOSITORY_URL>
cd smart-gallery-agent
2. Sanal ortam oluşturun
python -m venv .venv
Sanal ortamı etkinleştirin.
Windows:
.venv\Scripts\activate
Linux / macOS:
source .venv/bin/activate
3. Bağımlılıkları yükleyin
pip install -r requirements.txt
pip install -e .
4. Ollama modellerini indirin
Ollama servisinin kurulu ve çalışır durumda olduğundan emin olun. Ardından gerekli modelleri indirin:
ollama pull gemma3:4b
ollama pull qwen3:4b
Uygulamanın modellerle iletişim kurabilmesi için Ollama servisinin yerel API adresinde erişilebilir olması gerekir:
http://localhost:11434
5. Uygulamayı başlatın
Proje ana dizininde aşağıdaki komutu çalıştırın:
streamlit run app.py
Uygulama varsayılan olarak tarayıcıda http://localhost:8501 adresinde açılır.
Kullanım Akışı
1.	Uygulamayı başlatın ve ana sayfadan fotoğraf klasörünüzü seçin.
2.	Klasördeki görsellerin taranmasını başlatın.
3.	Fotoğrafların yapay zekâ tarafından analiz edilmesini sağlayın.
4.	Galeri sayfasından fotoğraflarınızı görüntüleyin.
5.	Doğal dil arama alanına istediğiniz fotoğrafı tarif eden bir ifade yazın.
6.	Oluşturulan arama sonuçlarını inceleyin ve albümlerinizi yönetin.
Örnek arama ifadeleri:
Doğa fotoğraflarımı bul.
Deniz içeren fotoğrafları göster.
2019 yılında çektiğim fotoğrafları bul.
Yemek fotoğraflarımı listele.
Veritabanı Yapısı
Uygulamada SQLite kullanılmaktadır. Veritabanı, data/gallery.db konumunda tutulur.
Veritabanı temel olarak şu veri gruplarını yönetir:
•	Fotoğraf kayıtları ve dosya metaverileri
•	Fotoğraf analiz sonuçları ve kategoriler
•	Yapay zekâ ve kullanıcı kaynaklı etiketler
•	Fotoğraf ve etiket ilişkileri
•	Albümler ve fotoğraf-albüm ilişkileri
Orijinal fotoğraf dosyaları veritabanına kopyalanmaz. Fotoğrafların dosya yolları ve bunlarla ilişkili analiz bilgileri saklanır.
Önemli Veri Yönetimi Notları
•	Albüm oluşturmak fotoğrafın mevcut konumunu değiştirmez.
•	Bir fotoğraf birden fazla albümde bulunabilir veya hiçbir albüme eklenmeden genel galeride görüntülenebilir.
•	Albümün silinmesi, albüm ile fotoğraflar arasındaki ilişkileri kaldırır; orijinal fotoğrafları silmez.
•	Bir fotoğrafın uygulama üzerinden silinmesi veritabanındaki kaydını ve ilişkili kayıtlarını kaldırır. Orijinal dosya bulunduğu klasörden silinmez.
•	Fotoğrafların yerel olarak işlenmesi, görsellerin bulut ortamına aktarılmasını gerektirmez.
Testler
Projedeki otomatik testler Pytest kullanılarak hazırlanmıştır. Testler; veritabanı işlemleri, fotoğraf tarama, görsel analiz ve analiz yanıtlarının ayrıştırılması gibi temel bileşenleri kapsar.
Testleri çalıştırmak için:
pytest
Mevcut Sınırlılıklar ve Gelecek Geliştirmeler
Mevcut sürüm yerel fotoğraf yönetimine odaklanmaktadır. Doğal dil sorgularının yorumlanmasındaki doğruluk, kullanılan yerel modelin kapasitesine ve sorgunun karmaşıklığına bağlıdır.
Gelecekte değerlendirilmesi planlanan geliştirmeler:
•	Android mobil uygulama desteği
•	Kullanıcı hesabı ve kişiselleştirme sistemi
•	Video içeriklerinin analizi ve aranması
•	Daha karmaşık doğal dil sorgularının desteklenmesi
•	Farklı donanımlarda performans ve uyumluluğun iyileştirilmesi
Katkıda Bulunma
Hata bildirimleri, geliştirme önerileri ve iyileştirme katkıları memnuniyetle karşılanır. Katkı sunmadan önce mevcut proje yapısının ve modüler tasarımın incelenmesi önerilir.
Lisans
Bu deponun lisans koşulları için proje kök dizinindeki LICENSE dosyasını kontrol edin.
laması. Kullanıcıların fotoğraf arşivlerini otomatik analiz etmesini, doğal dil komutlarıyla arama yapmasını ve albümler üzerinden düzenlemesini sağlar.
Proje Hakkında
Akıllı Galeri Yönetim Ajanı, kişisel fotoğraf arşivlerinin daha kolay aranması ve yönetilmesi amacıyla geliştirilmiştir. Uygulama, yerel dosya sistemi üzerinden seçilen fotoğraf klasörlerini tarar, görselleri yapay zekâ modelleriyle analiz eder ve elde edilen bilgileri SQLite veritabanında saklar.
Kullanıcılar, fotoğraflarını yalnızca dosya adlarına veya manuel kategorilere göre değil, görsel içeriklerine ve doğal dilde ifade ettikleri arama isteklerine göre de bulabilir.
Uygulama yerel çalışma yaklaşımını benimser. Orijinal fotoğraflar kullanıcının cihazındaki mevcut konumlarında kalır; bulut depolama alanına yüklenmez.
Temel Özellikler
•	Klasör tarama: Seçilen yerel klasörlerdeki JPG, JPEG, PNG ve WEBP uzantılı görsellerin taranması.
•	Görsel analizi: Gemma 3 4B modeliyle fotoğrafların içeriklerinin analiz edilmesi ve açıklama oluşturulması.
•	Otomatik kategorilendirme: Görsellerin içeriklerine göre ana kategorilere ayrılması.
•	Etiket oluşturma: Görsellerdeki nesne, sahne, etkinlik ve renk gibi bilgilerin analiz edilerek etiketlenmesi.
•	Metaveri yönetimi: Dosya adı, boyut, çözünürlük ve EXIF üzerinden elde edilebilen çekim tarihi gibi bilgilerin saklanması.
•	Doğal dilde arama: Qwen3 4B modeliyle Türkçe arama ifadelerinin yapılandırılmış filtrelere dönüştürülmesi.
•	Gelişmiş filtreleme: Kategori, etiket ve çekim tarihine göre fotoğraf aranması.
•	Albüm yönetimi: Albüm oluşturma, görüntüleme, güncelleme ve silme işlemleri.
•	Toplu işlemler: Birden fazla fotoğrafın seçilerek kopyalama ve silme işlemlerinin uygulanması.
Teknoloji Yığını
Teknoloji	Kullanım amacı
Python 3.11.9	Uygulama geliştirme dili
Streamlit 1.67.0	Kullanıcı arayüzü
SQLite 3.45.1	Yerel veritabanı
Ollama 0.40.19	Yerel yapay zekâ modellerinin çalıştırılması
Gemma 3 4B	Görsel içerik analizi
Qwen3 4B	Doğal dil sorgularının yorumlanması
Pytest	Otomatik testler
Sistem Mimarisi
Uygulama, fotoğraf tarama, analiz, veritabanı yönetimi, arama ve kullanıcı arayüzü bileşenlerine ayrılmış modüler bir yapıda geliştirilmiştir.
1. Fotoğraf Tarama
image_scanner.py, seçilen klasörlerdeki desteklenen görsel dosyalarını tespit eder. Dosya bilgileri ve erişilebilen EXIF metaverileri alınarak veritabanına kaydedilir. Aynı dosya yolunun tekrar kaydedilmesi engellenir.
2. Yapay Zekâ Destekli Görsel Analizi
image_analyzer.py ve ollama_client.py, Gemma 3 4B modeliyle iletişim kurar. Görsel analizinden elde edilen açıklama, sahne, kategori ve etiket bilgileri yapılandırılarak veritabanına aktarılır.
3. Doğal Dil Sorgularının Yorumlanması
query_interpreter.py, Qwen3 4B modelini kullanarak kullanıcının doğal dilde yazdığı arama isteğini yorumlar. Model yanıtı query_parser.py aracılığıyla doğrulanır ve kategori, etiket ve tarih gibi yapılandırılmış filtrelere dönüştürülür.
4. Veritabanı ve Arama
SQLite, fotoğraf kayıtlarını, analiz sonuçlarını, kategorileri, etiketleri ve albüm ilişkilerini saklar. Arama işlemleri oluşturulan filtreler üzerinden gerçekleştirilir.
5. Kullanıcı Arayüzü
Streamlit ile geliştirilen arayüz üzerinden klasör seçimi, fotoğraf tarama, analiz başlatma, galeri görüntüleme, doğal dilde arama, albüm yönetimi ve fotoğraf işlemleri gerçekleştirilir.
Kurulum
Gereksinimler
•	Python 3.11 veya üzeri
•	Ollama
•	Gemma 3 4B ve Qwen3 4B modellerini çalıştırmaya yeterli donanım
•	Git
1. Depoyu klonlayın
git clone <REPOSITORY_URL>
cd smart-gallery-agent
2. Sanal ortam oluşturun
python -m venv .venv
Sanal ortamı etkinleştirin.
Windows:
.venv\Scripts\activate
Linux / macOS:
source .venv/bin/activate
3. Bağımlılıkları yükleyin
pip install -r requirements.txt
pip install -e .
4. Ollama modellerini indirin
Ollama servisinin kurulu ve çalışır durumda olduğundan emin olun. Ardından gerekli modelleri indirin:
ollama pull gemma3:4b
ollama pull qwen3:4b
Uygulamanın modellerle iletişim kurabilmesi için Ollama servisinin yerel API adresinde erişilebilir olması gerekir:
http://localhost:11434
5. Uygulamayı başlatın
Proje ana dizininde aşağıdaki komutu çalıştırın:
streamlit run app.py
Uygulama varsayılan olarak tarayıcıda http://localhost:8501 adresinde açılır.
Kullanım Akışı
1.	Uygulamayı başlatın ve ana sayfadan fotoğraf klasörünüzü seçin.
2.	Klasördeki görsellerin taranmasını başlatın.
3.	Fotoğrafların yapay zekâ tarafından analiz edilmesini sağlayın.
4.	Galeri sayfasından fotoğraflarınızı görüntüleyin.
5.	Doğal dil arama alanına istediğiniz fotoğrafı tarif eden bir ifade yazın.
6.	Oluşturulan arama sonuçlarını inceleyin ve albümlerinizi yönetin.
Örnek arama ifadeleri:
Doğa fotoğraflarımı bul.
Deniz içeren fotoğrafları göster.
2019 yılında çektiğim fotoğrafları bul.
Yemek fotoğraflarımı listele.
Veritabanı Yapısı
Uygulamada SQLite kullanılmaktadır. Veritabanı, data/gallery.db konumunda tutulur.
Veritabanı temel olarak şu veri gruplarını yönetir:
•	Fotoğraf kayıtları ve dosya metaverileri
•	Fotoğraf analiz sonuçları ve kategoriler
•	Yapay zekâ ve kullanıcı kaynaklı etiketler
•	Fotoğraf ve etiket ilişkileri
•	Albümler ve fotoğraf-albüm ilişkileri
Orijinal fotoğraf dosyaları veritabanına kopyalanmaz. Fotoğrafların dosya yolları ve bunlarla ilişkili analiz bilgileri saklanır.
Önemli Veri Yönetimi Notları
•	Albüm oluşturmak fotoğrafın mevcut konumunu değiştirmez.
•	Bir fotoğraf birden fazla albümde bulunabilir veya hiçbir albüme eklenmeden genel galeride görüntülenebilir.
•	Albümün silinmesi, albüm ile fotoğraflar arasındaki ilişkileri kaldırır; orijinal fotoğrafları silmez.
•	Bir fotoğrafın uygulama üzerinden silinmesi veritabanındaki kaydını ve ilişkili kayıtlarını kaldırır. Orijinal dosya bulunduğu klasörden silinmez.
•	Fotoğrafların yerel olarak işlenmesi, görsellerin bulut ortamına aktarılmasını gerektirmez.
Proje Yapısı
smart-gallery-agent/
│
├── data/
│   └── gallery.db
│
├── docs/
│   └── architecture.md
│
├── src/
│   └── gallery_agent/
│       ├── analysis/
│       │   ├── image_analyzer.py
│       │   ├── ollama_client.py
│       │   ├── prompt.py
│       │   ├── query_interpreter.py
│       │   ├── query_parser.py
│       │   ├── query_prompt.py
│       │   └── response_parser.py
│       │
│       ├── database/
│       │   ├── repositories/
│       │   │   ├── album_repository.py
│       │   │   ├── analysis_repository.py
│       │   │   ├── category_repository.py
│       │   │   ├── image_repository.py
│       │   │   └── tag_repository.py
│       │   ├── connection.py
│       │   ├── models.py
│       │   └── repository.py
│       │
│       ├── file_manager/
│       │   └── deletion_service.py
│       │
│       ├── scanner/
│       │   └── image_scanner.py
│       │
│       └── ui/
│           ├── pages/
│           │   ├── albums.py
│           │   ├── gallery.py
│           │   ├── home.py
│           │   ├── operations.py
│           │   └── settings.py
│           ├── main.py
│           ├── sidebar.py
│           └── theme.py
│
├── tests/
│   ├── conftest.py
│   ├── test_analysis_parser.py
│   ├── test_database.py
│   ├── test_image_analyzer.py
│   └── test_scanner.py
│
├── app.py
├── pyproject.toml
├── requirements.txt
└── README.md
Testler
Projedeki otomatik testler Pytest kullanılarak hazırlanmıştır. Testler; veritabanı işlemleri, fotoğraf tarama, görsel analiz ve analiz yanıtlarının ayrıştırılması gibi temel bileşenleri kapsar.
Testleri çalıştırmak için:
pytest
Mevcut Sınırlılıklar ve Gelecek Geliştirmeler
Mevcut sürüm yerel fotoğraf yönetimine odaklanmaktadır. Doğal dil sorgularının yorumlanmasındaki doğruluk, kullanılan yerel modelin kapasitesine ve sorgunun karmaşıklığına bağlıdır.
Gelecekte değerlendirilmesi planlanan geliştirmeler:
•	Android mobil uygulama desteği
•	Kullanıcı hesabı ve kişiselleştirme sistemi
•	Video içeriklerinin analizi ve aranması
•	Daha karmaşık doğal dil sorgularının desteklenmesi
•	Farklı donanımlarda performans ve uyumluluğun iyileştirilmesi
Katkıda Bulunma
Hata bildirimleri, geliştirme önerileri ve iyileştirme katkıları memnuniyetle karşılanır. Katkı sunmadan önce mevcut proje yapısının ve modüler tasarımın incelenmesi önerilir.
