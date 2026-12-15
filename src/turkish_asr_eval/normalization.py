"""Turkish transcript normalization for scoring."""

import re
import unicodedata

_NUMBER = re.compile(r"(?<!\w)([+−-]?)([0-9]+)(?:,([0-9]+))?\b")


def _integer(n: int) -> str:
    """Tam sayıları Türkçe okunuşlarına çevirir (0 - 999.999)."""
    if n == 0:
        return 'sıfır'
    birler = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']
    onlar = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']

    def iki_basamak(x):
        return (onlar[x // 10] + ' ' + birler[x % 10]).strip()

    def uc_basamak(x):
        yuz = x // 100
        kalan = x % 100
        sonuc = ''
        if yuz > 1:
            sonuc = birler[yuz] + ' yüz'
        elif yuz == 1:
            sonuc = 'yüz'
        if kalan > 0:
            sonuc = (sonuc + ' ' + iki_basamak(kalan)).strip()
        return sonuc

    if n < 100:
        return iki_basamak(n)
    if n < 1000:
        return uc_basamak(n)
    if n < 1000000:
        bin = n // 1000
        kalan = n % 1000
        bin_str = 'bin' if bin == 1 else uc_basamak(bin) + ' bin'
        kalan_str = uc_basamak(kalan) if kalan > 0 else ''
        return (bin_str + ' ' + kalan_str).strip()
    return str(n)


def _digits(digits: str) -> str:
    if len(digits) > 6 or digits.startswith("0"):
        return " ".join(_integer(int(d)) for d in digits)
    return _integer(int(digits))


def _spoken(match: re.Match[str]) -> str:
    sign, whole, fraction = match.groups()
    text = {"-": "eksi ", "−": "eksi ", "+": "artı ", "": ""}[sign] + _digits(whole)
    if fraction:
        text += " virgül " + _digits(fraction)
    return text


def normalize_turkish(
    text: str, *, normalize_numbers: bool = True, fold_circumflex: bool = False
) -> str:
    """Return NFC Turkish lowercase text with normalized spacing and punctuation."""
    text = unicodedata.normalize("NFC", text).replace("İ", "i").replace("I", "ı").lower()
    if fold_circumflex:
        text = text.translate(str.maketrans("âîû", "aiu"))
    if normalize_numbers:
        text = _NUMBER.sub(_spoken, text)
    text = re.sub(r"['’‘\x60]", "", text)
    punctuation = r"[^\w\s]|_" if normalize_numbers else r"[^\w\s+−,-]|_"
    return " ".join(re.sub(punctuation, " ", text).split())
