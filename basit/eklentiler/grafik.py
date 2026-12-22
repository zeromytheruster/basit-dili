"""Grafik/Çizim eklentisi."""
import math

from basit.degerler import sayi_mi, goster
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("grafik", "Grafik çizme ve geometrik işlevler")


@KAYIT.islev("cizgi", "İki nokta arasında bir doğru çizer (yazdırılmış koordinatlar)")
def _cizgi(x1, y1, x2, y2):
    """(x1,y1) ve (x2,y2) noktaları arasındaki doğrunun denklemi."""
    if not sayi_mi(x1) or not sayi_mi(y1) or not sayi_mi(x2) or not sayi_mi(y2):
        raise BasitHata("cizgi() dört sayı ister (x1, y1, x2, y2)", kod="BAS404")

    if abs(x2 - x1) < 1e-10:
        if abs(y2 - y1) < 1e-10:
            raise BasitHata("cizgi() iki farklı nokta ister", kod="BAS404")
        return f"x = {goster(x1)}"
    m = (y2 - y1) / (x2 - x1)

    c = y1 - m * x1

    return f"y = {goster(m, tirnak=False)}x + {goster(c, tirnak=False)}"


@KAYIT.islev("dikdortgen", "Dikdörtgenin köşelerini ve alanını çizer (yazdırılmış)")
def _dikdortgen(x, y, en, yuk):
    """(x,y) köşegeninden, en x ekseninde, yuk y ekseninde."""
    if not sayi_mi(x) or not sayi_mi(y) or not sayi_mi(en) or not sayi_mi(yuk):
        raise BasitHata("dikdortgen() dört sayı ister (x, y, en, yuk)", kod="BAS404")

    if en <= 0 or yuk <= 0:
        raise BasitHata("dikdortgen() pozitif boyutlar ister", kod="BAS404")

    alan = en * yuk
    cevre = 2 * (en + yuk)

    return f"Dikdörtgen:\n  Köşegen: ({x}, {y})\n  Kenarlar: {en} x {yuk}\n  Alan: {alan}\n  Çevre: {cevre}"


@KAYIT.islev("ucgen", "Üçgenin köşelerini ve alanını çizer (yazdırılmış)")
def _ucgen(x1, y1, x2, y2, x3, y3):
    """(x1,y1), (x2,y2), (x3,y3) noktaları."""
    if not sayi_mi(x1) or not sayi_mi(y1) or not sayi_mi(x2) or not sayi_mi(y2) or \
       not sayi_mi(x3) or not sayi_mi(y3):
        raise BasitHata("ucgen() altı sayı ister (x1,y1,x2,y2,x3,y3)", kod="BAS404")

    # Köşe koordinatlarından alan
    alan = abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)) / 2

    return f"Üçgen:\n  Köşeler: ({x1},{y1}), ({x2},{y2}), ({x3},{y3})\n  Alan: {alan:.2f}"


@KAYIT.islev("daire", "Dairenin merkezini ve yarıçapını çizer (yazdırılmış)")
def _daire(merkez_x, merkez_y, yaricap):
    """Merkez: (merkez_x, merkez_y), yarıçap: yaricap."""
    if not sayi_mi(merkez_x) or not sayi_mi(merkez_y) or not sayi_mi(yaricap):
        raise BasitHata("daire() üç sayı ister (merkez_x, merkez_y, yaricap)", kod="BAS404")

    if yaricap <= 0:
        raise BasitHata("daire() pozitif yarıçap ister", kod="BAS404")

    cevre = 2 * math.pi * yaricap
    alan = math.pi * yaricap ** 2

    return f"Daire:\n  Merkez: ({merkez_x}, {merkez_y})\n  Yarıçap: {yaricap}\n  Çevre: {cevre:.2f}\n  Alan: {alan:.2f}"


@KAYIT.islev("kare", "Karenin köşelerini ve alanını çizer (yazdırılmış)")
def _kare(x, y, kenar):
    """(x,y) köşegeninden, kenar uzunluğu."""
    if not sayi_mi(x) or not sayi_mi(y) or not sayi_mi(kenar):
        raise BasitHata("kare() üç sayı ister (x, y, kenar)", kod="BAS404")

    if kenar <= 0:
        raise BasitHata("kare() pozitif kenar uzunluğu ister", kod="BAS404")

    alan = kenar ** 2
    cevre = 4 * kenar

    return f"Kare:\n  Köşegen: ({x}, {y})\n  Kenar: {kenar}\n  Alan: {alan}\n  Çevre: {cevre}"


@KAYIT.islev("cember", "Dairenin çevresini çizer (yazdırılmış)")
def _cember(yaricap):
    """Yarıçapı yaricap olan dairenin çevresi."""
    if not sayi_mi(yaricap) or yaricap <= 0:
        raise BasitHata("cember() pozitif yarıçap ister", kod="BAS404")

    cevre = 2 * math.pi * yaricap

    return f"Cember:\n  Yarıçap: {yaricap}\n  Çevre: {cevre:.2f}"


@KAYIT.islev("yari_cevre", "Üçgenin yarı çevresini hesaplar")
def _yari_cevre(a, b, c):
    """a, b, c kenar uzunlukları."""
    if not sayi_mi(a) or not sayi_mi(b) or not sayi_mi(c):
        raise BasitHata("yari_cevre() üç sayı ister (a, b, c)", kod="BAS404")

    return (a + b + c) / 2


@KAYIT.islev("alan_heron", "Üçgenin alanını Heron formülü ile hesaplar")
def _alan_heron(a, b, c):
    """a, b, c kenar uzunlukları."""
    if not sayi_mi(a) or not sayi_mi(b) or not sayi_mi(c):
        raise BasitHata("alan_heron() üç sayı ister (a, b, c)", kod="BAS404")
    if min(a, b, c) <= 0 or a + b <= c or a + c <= b or b + c <= a:
        raise BasitHata("alan_heron() geçerli üçgen kenarları ister", kod="BAS404")

    yari_cevre = (a + b + c) / 2
    alan = math.sqrt(yari_cevre * (yari_cevre - a) * (yari_cevre - b) * (yari_cevre - c))

    return alan


@KAYIT.islev("pik", "Pik teoremi ile çokgenin alanını hesaplar")
def _pik(noktalar):
    """noktalar: [(x1,y1), (x2,y2), ...] şeklinde liste."""
    if not isinstance(noktalar, list) or len(noktalar) < 3:
        raise BasitHata("pik() en az 3 nokta içeren liste ister", kod="BAS404")
    if any(not isinstance(n, list) or len(n) != 2 or not all(sayi_mi(v) for v in n)
           for n in noktalar):
        raise BasitHata("pik() iki sayıdan oluşan nokta listeleri ister", kod="BAS404")

    # Pik teoremi (shoelace formula)
    n = len(noktalar)
    alan = 0

    for i in range(n):
        x1, y1 = noktalar[i]
        x2, y2 = noktalar[(i + 1) % n]
        alan += x1 * y2
        alan -= y1 * x2

    return abs(alan) / 2


@KAYIT.islev("mesafe", "İki nokta arasındaki mesafeyi hesaplar")
def _mesafe(x1, y1, x2, y2):
    """(x1,y1) ve (x2,y2) noktaları."""
    if not sayi_mi(x1) or not sayi_mi(y1) or not sayi_mi(x2) or not sayi_mi(y2):
        raise BasitHata("mesafe() dört sayı ister (x1, y1, x2, y2)", kod="BAS404")

    return math.hypot(x2 - x1, y2 - y1)


@KAYIT.islev("ortak_kok", "İki ikinci dereceden denklemin ortak kökünü bulur (varsa)")
def _ortak_kok(a1, b1, c1, a2, b2, c2):
    """a1x²+b1x+c1=0 ve a2x²+b2x+c2=0 denklemleri."""
    if not sayi_mi(a1) or not sayi_mi(b1) or not sayi_mi(c1) or \
       not sayi_mi(a2) or not sayi_mi(b2) or not sayi_mi(c2):
        raise BasitHata("ortak_kok() altı sayı ister (a1,b1,c1,a2,b2,c2)", kod="BAS404")

    if a1 == 0 or a2 == 0:
        raise BasitHata("ortak_kok() ikinci dereceden iki denklem ister", kod="BAS404")
    delta = b1 * b1 - 4 * a1 * c1
    if delta < 0:
        return "Ortak kök yok (gerçek sayılarda)"
    for kok in ((-b1 + math.sqrt(delta)) / (2 * a1),
                (-b1 - math.sqrt(delta)) / (2 * a1)):
        artik = a2 * kok * kok + b2 * kok + c2
        olcek = abs(a2 * kok * kok) + abs(b2 * kok) + abs(c2)
        if abs(artik) <= 1e-9 * max(1, olcek):
            return kok
    return "Ortak kök yok"


KAYIT.sabit("pi", math.pi, "Pi sayısı")
KAYIT.sabit("euler", math.e, "Euler sayısı")
