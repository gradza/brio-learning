"""Verifikasi perilaku dateutil.parser.parse dari source asli (_parser.py).

Membuktikan alur 3+ level dan celah dokumentasi seputar nama zona waktu tak dikenal.
Sumber: https://github.com/dateutil/dateutil (master), file src/dateutil/parser/_parser.py
dateutil terpasang: 2.8.2
"""
import warnings
from datetime import datetime

from dateutil.parser import parse, ParserError

print("== 1) Alur normal: parse('2026-11-20 10:30:00') ==")
print("   ", parse("2026-11-20 10:30:00"))

print("== 2) Time-only: parse('15:30') memakai default = hari ini jam 00:00 ==")
print("   ", parse("15:30"), "(tanggal = hari ini:", datetime.now().date(), ")")

print("== 3) Fuzzy: parse('Today is January 1, 2047 at 8:21:00AM', fuzzy_with_tokens=True) ==")
print("   ", parse("Today is January 1, 2047 at 8:21:00AM", fuzzy_with_tokens=True))

print("== 4) Error: parse('2026-02-30') -> ParserError (ValueError dibungkus di parser.parse) ==")
try:
    parse("2026-02-30")
except ParserError as e:
    print("    ParserError:", e)

print("== 5) Error: parse('hello world') -> ParserError 'Unknown string format' ==")
try:
    parse("hello world")
except ParserError as e:
    print("    ParserError:", e)

print("== 6) CELAH DOKUMENTASI: parse('2026-11-20 10:00 WIB') ==")
print("    Dok parse() hanya bilang ParserError untuk format tak dikenal / tzinfo tak valid.")
print("    Kenyataan (kode _build_tzaware, _parser.py): nama zona waktu yang dikenali")
print("    tapi tak dipahami HANYA memicu UnknownTimezoneWarning lalu mengembalikan")
print("    datetime NAIF — tanpa error. Buktikan:")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    hasil = parse("2026-11-20 10:00 WIB")
    print("    hasil:", hasil, "| tzinfo:", hasil.tzinfo, "| naive:", hasil.tzinfo is None)
    for x in w:
        print("    warning:", x.category.__name__, "->", str(x.message)[:160])

print("== 7) Pembanding: zona waktu dikenal (UTC) tetap aware ==")
print("   ", parse("2026-11-20 10:00 UTC"))

print("== 8) Pembanding: tzinfos eksplisit membuat WIB dikenali ==")
from dateutil.tz import tzoffset
print("   ", parse("2026-11-20 10:00 WIB", tzinfos={"WIB": tzoffset("WIB", 7 * 3600)}))
