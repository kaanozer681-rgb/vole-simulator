  # memory.py - Bellek islemleri ve dosya yukleme (Rol A)

class Memory:
    def __init__(self):
        # 256 hucrelik bellek (00 - FF arasi)
        self.bellek = [0] * 256
        # program ilk yuklendigindeki halini sakliyoruz ki degisenleri bulalim
        self.ilk_bellek = [0] * 256

    def oku(self, adres):
        return self.bellek[adres % 256]

    def yaz(self, adres, deger):
        self.bellek[adres % 256] = deger % 256

    def degisen_hucreler(self):
        degisenler = []
        for i in range(256):
            if self.bellek[i] != self.ilk_bellek[i]:
                degisenler.append((i, self.bellek[i]))
        return degisenler  
        
    def dosya_yukle(self, dosya_yolu):
        hatalar = []
        gecici_liste = []

        try:
            f = open(dosya_yolu, "r", encoding="utf-8")
            satirlar = f.readlines()
            f.close()
        except Exception as e:
            return ["Dosya acilamadi: " + str(e)]

        satir_no = 0
        for ham_satir in satirlar:
            satir_no += 1
            if ";" in ham_satir:
                parca = ham_satir.split(";")[0]
            else:
                parca = ham_satir

            satir = parca.strip()
            if satir == "":
                continue

            if ":" not in satir:
                hatalar.append(f"Satir {satir_no}: ':' eksik -> {ham_satir.strip()}")
                continue

            bolumler = satir.split(":", 1)
            adres_str = bolumler[0].strip()
            deger_str = bolumler[1].strip()

            if len(adres_str) != 2 or not self.hex_mi(adres_str):
                hatalar.append(f"Satir {satir_no}: Gecersiz adres '{adres_str}'")
                continue

            adres = int(adres_str, 16)

            if (len(deger_str) != 2 and len(deger_str) != 4) or not self.hex_mi(deger_str):
                hatalar.append(f"Satir {satir_no}: Gecersiz deger '{deger_str}'")
                continue

            if len(deger_str) == 4 and adres == 255:
                hatalar.append(f"Satir {satir_no}: FF adresine 2 baytlik komut sigmaz")
                continue

            if len(deger_str) == 2:
                bayt = int(deger_str, 16)
                gecici_liste.append((adres, [bayt]))
            else:
                b1 = int(deger_str[0:2], 16)
                b2 = int(deger_str[2:4], 16)
                gecici_liste.append((adres, [b1, b2]))

        if len(hatalar) > 0:
            return hatalar

        for adres, baytlar in gecici_liste:
            for i in range(len(baytlar)):
                self.yaz(adres + i, baytlar[i])

        for i in range(256):
            self.ilk_bellek[i] = self.bellek[i]

        return []

    def hex_mi(self, metin):
        gecerli = "0123456789abcdefABCDEF"
        for ch in metin:
            if ch not in gecerli:
                return False
        return True
