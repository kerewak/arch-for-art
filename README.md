# Arch/Archive for art

Görsel Programlama dersim için yapmış olduğum dönem projesi. Python dilinde PyQt5 kütüphanesi ile yazıldı.

Uygulama sanat galerilerindeki eser verilerini ve eser-sergi-sanatçı-müşteri ilişkilerini kaydetmeyi sağlar.
Satış ve rezerve işlemlerini gerçekleştirir, satış ve ziyaretçi sayısının grafiğini oluşturur. 

![ana_ekran](data/ana_ekran.png)
_Arşiv Ekranı_ 
<br>
<br>
<br>


###### 
## Nasıl kullanılır?

Alt kısımdaki butonlardan eser  sergi, sanatçı, müşteri, günlük ziyaretçi oluşturulabilir ve güncellenebilir ayrıca ayarlar penceresine erişilebilir.
_Eser Ekle, Sergi Ekle, Sanatçı Ekle, Müşteri Ekle, Ziyaretçi Ekle_

Arşiv sekmesindeki eserlere tıklanarak eserlerin düzenlenebileceği Eser Odak penceresi açılır.

![eser_odak](data/eser_odak.png)
_Eser Odak_
<br>
<br>
<br>


Liste ekranında eserlerin, satılmış olan eserlerin, günlük ziyaretçi sayısının, sanatçıların ve müşterilerin detaylı bilgileri yer almaktadır, Listelerde filtreleme ihtiyacı, aralarındaki ilişkilerin de listelenmesiyle giderilmiştir. Örneğin sanatçının eserlerinin,  müşterinin rezerve ettiği ve satın aldığı eserlerin de listede yer alması gibi.

![liste_ekrani](data/liste_ekrani.png)
_Liste Ekranı_
<br>
<br>
<br>

Grafik ekranında eser satışlarının ve günlük ziyaretçi sayılarının grafiği bulunmaktadır. İlgili işlemler sonucu grafikler güncellenmektedir.

![grafik_ekrani](data/grafik_ekrani.png)
_Grafik Ekranı_
<br>
<br>
<br>

## Nasıl Kurulur?

```bash
# Kullanım için Python3 bilgisayarınızda yüklü olmalıdır.
pip install -r requirements.txt
# Çalıştırmak için:
python3 main.py
```