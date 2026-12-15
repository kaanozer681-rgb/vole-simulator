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

def rol_a_komut_calistir(opcode, r, xy, s, x, registers, memory, float_cozucu=None):
    # 1 RXY: bellekten R yazmacina yukle
    if opcode == 1:
        deger = memory.oku(xy)
        registers[r] = deger
        return None, f"LOAD R{r:X} <- [{xy:02X}]"

    # 2 RXY: R yazmacina direkt XY sayisini yukle
    elif opcode == 2:
        registers[r] = xy
        return None, f"LOAD R{r:X} <- {xy:02X}"

    # 3 RXY: R yazmacini XY bellek adresine kaydet
    elif opcode == 3:
        memory.yaz(xy, registers[r])
        return None, f"STORE [{xy:02X}] <- R{r:X}"

    # D R0S: S yazmacindaki adresten okuyup R'ye yaz
    elif opcode == 13:
        hedef_adres = registers[s]
        deger = memory.oku(hedef_adres)
        registers[r] = deger
        return None, f"LOAD R{r:X} <- [[R{s:X}]]"

    # E R0S: R yazmacini S yazmacindaki adrese yaz
    elif opcode == 14:
        hedef_adres = registers[s]
        memory.yaz(hedef_adres, registers[r])
        return None, f"STORE [[R{s:X}]] <- R{r:X}"

    # F R0X: R yazmacini yazdir
    elif opcode == 15:
        val = registers[r]
        if x == 0:
            sonuc = f"{val:02X}"
        elif x == 1:
            if val >= 128:
                sonuc = str(val - 256)
            else:
                sonuc = str(val)
        elif x == 2:
            sonuc = chr(val)
        elif x == 3:
            if float_cozucu != None:
                sonuc = str(float_cozucu(val))
            else:
                sonuc = str(basit_float8_coz(val))
        else:
            sonuc = "?"
        return sonuc, f"OUT R{r:X} (mode {x})"

    return None, ""


def basit_float8_coz(bayt):
    if bayt == 0:
        return 0.0
    if bayt >= 128:
        isaret = -1.0
    else:
        isaret = 1.0
    us_bitleri = (bayt // 16) % 8
    us = us_bitleri - 4
    mantis = (bayt % 16) / 16.0
    return isaret * mantis * (2 ** us)
