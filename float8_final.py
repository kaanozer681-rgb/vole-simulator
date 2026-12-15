# float8.py - 8 bitlik kayan nokta (Rol C)
# Biçim: 1 işaret biti | 3 bit üs (excess-4) | 4 bit mantis (taban noktası solda)
# KURAL: İşlemler bit desenleri üzerinde çalışmalı. Python float YALNIZCA
#        F komutunun X=3 modunda yazdırırken kullanılabilir.

class FloatOverflow(Exception):
    """Üs 3'ün üstüne çıktığında fırlatılır -> vole.py 'FLOAT OVERFLOW' ile durur."""
    pass


def alanlari_ayir(bayt):
    """bayt (0-255) -> (işaret, üs, mantis) döner."""
    bayt = int(bayt) & 0xFF
    isaret = (bayt >> 7) & 0b1
    us = ((bayt >> 4) & 0b111) - 4
    mantis = bayt & 0b1111
    return isaret, us, mantis


def coz(bayt):
    """bayt -> yazdırılacak değer (F R03 için)."""
    isaret, us, mantis = alanlari_ayir(bayt)

    if bayt == 0 or mantis == 0:
        return 0.0

    # Mantis: 0.mmmm (4 bitlik kesir)
    deger = mantis / 16.0
    deger *= 2 ** us

    if isaret:
        deger = -deger

    return deger


def topla(a, b):
    """İki 8 bitlik kayan noktalı sayıyı topla ve 8 bitlik sonuç döndür.
    Alanları çöz -> üsleri hizala -> işaretli topla -> normalleştir
    -> kes (yuvarlama yok) -> tekrar paketle.
    Üs > 3 -> FloatOverflow; üs < -4 -> 0; sıfır = 00000000.
    """
    a = int(a) & 0xFF
    b = int(b) & 0xFF

    sa, ea, ma = alanlari_ayir(a)
    sb, eb, mb = alanlari_ayir(b)

    # Mantis sıfırsa sayı sıfırdır.
    if ma == 0:
        return b
    if mb == 0:
        return a

    # Mantis değerlerini ortak üs seviyesine getir.
    ortak_us = max(ea, eb)
    mantis_a = ma << (ortak_us - ea)
    mantis_b = mb << (ortak_us - eb)

    # İşaretli mantisleri topla.
    toplam = (-mantis_a if sa else mantis_a) + (-mantis_b if sb else mantis_b)

    if toplam == 0:
        return 0

    sonuc_isaret = 1 if toplam < 0 else 0
    toplam = abs(toplam)

    # Sonucu 4 bit mantise sığacak biçimde normalleştir.
    sonuc_us = ortak_us
    while toplam >= 16:
        toplam >>= 1
        sonuc_us += 1

    while toplam < 8 and sonuc_us > -4:
        toplam <<= 1
        sonuc_us -= 1

    # Üs aralığı ve sıfıra düşürme kuralları.
    if sonuc_us > 3:
        raise FloatOverflow
    if sonuc_us < -4:
        return 0

    # 4 bit mantise kes (yuvarlama yok).
    sonuc_mantis = toplam & 0b1111

    if sonuc_mantis == 0:
        return 0

    return ((sonuc_isaret << 7) | ((sonuc_us + 4) << 4) | sonuc_mantis) & 0xFF
