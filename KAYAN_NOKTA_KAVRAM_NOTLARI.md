# 8 bitlik kayan nokta — kavram notları (algoritma yok)

Bit düzeni: `S EEE MMMM`
- S: işaret (1 = negatif)
- EEE: üs, excess-4 gösterim: saklanan değer − 4 = gerçek üs (000→−4 … 111→+3)
- MMMM: mantis; değer = 0.MMMM (ikilik, taban noktası en soldaki bitin önünde)

Değer = (±) 0.MMMM(ikilik) × 2^(gerçek üs)

Örnek (ders kitabındaki): 2½ = 10.1(ikilik) = 0.101 × 2^2
→ gerçek üs 2 → saklanan 6 = 110, mantis 1010 → `0110 1010` = `6A`.

Normalleştirilmiş: mantisin ilk biti 1 (sıfır hariç; sıfır = 00000000).

Düşünmen gereken sorular (kodu sen tasarla):
1. Toplamadan önce iki sayının üsleri eşit olmalı: hangisini, hangi yöne kaydırırsın? Kaydırırken düşen bitlere ne olur?
2. İşaretler farklıysa mantisleri nasıl toplarsın? Sonuç negatif çıkarsa?
3. Toplam mantis 4 bite sığmazsa (taşma) ya da baştaki 0'lar varsa normalleştirme ne yapar?
4. "Kes, yuvarlama" kuralı hangi adımda uygulanır? (2½ + ⅛ = 2½ örneğini elle çöz.)
5. Üs +3'ü aşarsa / −4'ün altına inerse ne olur?

Kodunu yazdıktan sonra istersen inceletebilirsin (turuncu düzey: inceleme serbest, yazdırma yasak) ve formda beyan et.
