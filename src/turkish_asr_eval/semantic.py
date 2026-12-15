"""Conservative checks for explicit Turkish values and negation markers."""

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher

from .normalization import normalize_turkish

_MONTHS = "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split()
_CARDINAL = r"(?:sıfır|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|milyon|milyar)"
_NUMBER = rf"(?:(?:eksi|artı|yüzde) )?{_CARDINAL}(?: (?:{_CARDINAL}|virgül))*"
_VALUES = re.compile(
    rf"\b(?:(?P<date>{_NUMBER} (?:{'|'.join(_MONTHS)})(?: (?:iki bin|bin dokuz yüz)(?: {_CARDINAL})*)?)"
    rf"|(?P<time>saat {_NUMBER})"
    rf"|(?P<money>{_NUMBER} (?:lira|dolar|avro|kuruş)(?: {_NUMBER} kuruş)?)"
    rf"|(?P<number>{_NUMBER})"
    r"|(?P<negation>değil(?:im|sin|iz|siniz|ler|di)?|yok(?:tur|tu)?|hayır|asla|"
    r"(?:et|git|gel|ver|al|gönder|öde|aç|kapat|sil|yap|ara|iç|iste|onayla|iptal)"
    r"m(?:a|e|ayın|eyin|ayınız|eyiniz|adı|edi|ıyor|iyor|uyor|üyor|ayacak|eyecek|az|ez)"
    r"(?:um|ım|im|üm|sun|sın|sin|sün|uz|ız|iz|üz|lar|ler|m|k)?))\b"
)
_CURRENCY = {
    "₺": "lira", "tl": "lira", "try": "lira", "lira": "lira",
    "$": "dolar", "usd": "dolar", "dolar": "dolar",
    "€": "avro", "eur": "avro", "euro": "avro", "avro": "avro",
}
_AMOUNT = r"[+−-]?(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?"
_UNIT = "|".join(re.escape(unit) for unit in _CURRENCY)
_MONEY = re.compile(rf"(?<!\w)(?:({_UNIT})\s*({_AMOUNT})(?!\w)|({_AMOUNT})\s*({_UNIT})(?!\w))")


@dataclass(frozen=True)
class Finding:
    kind: str
    reference: str
    hypothesis: str


def _money(match: re.Match) -> str:
    prefix, value, amount, suffix = match.groups()
    whole, _, fraction = (value or amount).replace(".", "").partition(",")
    unit = _CURRENCY[prefix or suffix]
    if unit == "lira" and 0 < len(fraction) <= 2:
        cents = int(fraction.ljust(2, "0"))
        return f"{whole} lira" + (f" {cents} kuruş" if cents else "")
    return f"{whole}{',' + fraction if fraction else ''} {unit}"


def _date(match: re.Match) -> str:
    day, month, year = map(int, match.groups())
    if 1 <= day <= 31 and 1 <= month <= 12:
        return f"{day} {_MONTHS[month - 1]} {year}"
    return match[0]


def _time(match: re.Match) -> str:
    hour, minute = map(int, match.groups())
    return f"saat {hour} {minute} dakika" if hour < 24 and minute < 60 else match[0]


def _values(text: str) -> dict[str, list[str]]:
    text = unicodedata.normalize("NFC", text).replace("İ", "i").replace("I", "ı").lower()
    text = re.sub(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b", _date, text)
    text = re.sub(r"\b(?:saat\s+)?(\d{1,2}):(\d{2})\b", _time, text)
    text = _MONEY.sub(_money, text)
    text = re.sub(rf"\b(?:{_UNIT})\b", lambda m: _CURRENCY[m[0]], text)
    text = re.sub(r"%\s*(?=\d)", "yüzde ", text)
    text = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", text)
    text = re.sub(r"['’]\w+", "", text)
    values: dict[str, list[str]] = {}
    for match in _VALUES.finditer(normalize_turkish(text)):
        values.setdefault(match.lastgroup, []).append(match[0])
    return values


def compare_values(reference: str, hypothesis: str) -> tuple[Finding, ...]:
    """Compare ordered expressions by kind. Missing spans use the empty string."""
    left, right = _values(reference), _values(hypothesis)
    findings = []
    for key in dict.fromkeys([*left, *right]):
        a, b = left.get(key, []), right.get(key, [])
        if key == "negation" and len(a) == len(b):
            continue
        for op, i, j, k, end in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != "equal":
                findings.append(Finding(key, " | ".join(a[i:j]), " | ".join(b[k:end])))
    return tuple(findings)
