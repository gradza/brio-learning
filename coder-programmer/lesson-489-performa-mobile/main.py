# 489 Performa mobile — PENGGANTI JUJUR: tanpa emulator/profile mode.
# Simulasi render daftar 1000 item: render-semua vs render-malas (window),
# budget frame 16,7ms (60fps), deteksi jank, audit kebocoran listener/controller.
import time

TOTAL_ITEM = 1000
ITEM_TERLIHAT = 20
OVERSCAN = 5
BIAYA_PER_ITEM_MS = 0.05   # biaya render+layout per item (simulasi)
BIAYA_TETAP_MS = 1.2       # biaya frame tetap: input, compositing
BUDGET_FRAME_MS = 16.7     # 1000ms / 60fps


def biaya_frame(jumlah_render):
    return BIAYA_TETAP_MS + jumlah_render * BIAYA_PER_ITEM_MS


def render_window(offset, total=TOTAL_ITEM, terlihat=ITEM_TERLIHAT, overscan=OVERSCAN):
    # Hanya item di jendela terlihat + overscan yang dirender (ListView.builder).
    awal = max(0, offset - overscan)
    akhir = min(total, offset + terlihat + overscan)
    return list(range(awal, akhir))


class EventBus:
    def __init__(self):
        self.listeners = {}

    def on(self, event, fn):
        self.listeners.setdefault(event, []).append(fn)

    def off(self, event, fn):
        if fn in self.listeners.get(event, []):
            self.listeners[event].remove(fn)

    def jumlah_listener(self):
        return sum(len(v) for v in self.listeners.values())


class Controller:
    # Controller yang benar: dispose() melepas semua listener-nya.
    def __init__(self, bus, nama):
        self.bus, self.nama = bus, nama
        self._handler = lambda e: None
        bus.on("scroll", self._handler)
        bus.on("resize", self._handler)

    def dispose(self):
        self.bus.off("scroll", self._handler)
        self.bus.off("resize", self._handler)


class ControllerBocor:
    # Anti-pola: tidak pernah melepas listener saat layar ditutup.
    def __init__(self, bus):
        self._handler = lambda e: None
        bus.on("scroll", self._handler)
        bus.on("resize", self._handler)
    # tidak ada dispose()


def main():
    # --- Render semua vs render malas ---
    biaya_semua = biaya_frame(TOTAL_ITEM)
    jendela = render_window(offset=500)
    biaya_malas = biaya_frame(len(jendela))

    assert len(jendela) == ITEM_TERLIHAT + 2 * OVERSCAN == 30
    assert biaya_semua > BUDGET_FRAME_MS, "render semua harus jank"
    assert biaya_malas < BUDGET_FRAME_MS, "render malas harus dalam budget"
    fps_semua = 1000 / biaya_semua
    fps_malas = min(60.0, 1000 / biaya_malas)
    assert fps_semua < 60 and fps_malas == 60.0

    # Scroll ke ujung: jendela tidak melewati batas daftar.
    ujung = render_window(offset=995)
    assert ujung[-1] == 999 and len(ujung) <= 30
    awal = render_window(offset=0)
    assert awal[0] == 0 and len(awal) == 25

    # Simulasi 120 frame scroll: hitung frame jank kedua strategi.
    jank_semua = sum(1 for f in range(120) if biaya_frame(TOTAL_ITEM) > BUDGET_FRAME_MS)
    jank_malas = sum(1 for f in range(120)
                     if biaya_frame(len(render_window(f * 8))) > BUDGET_FRAME_MS)
    assert jank_semua == 120 and jank_malas == 0

    # Pengukuran nyata kecil: membangun 1000 widget-data vs 30.
    t0 = time.perf_counter()
    semua = [{"id": i, "judul": f"Item {i}"} for i in range(TOTAL_ITEM)]
    t_semua = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    malas = [{"id": i, "judul": f"Item {i}"} for i in jendela]
    t_malas = (time.perf_counter() - t0) * 1000
    assert len(semua) == 1000 and len(malas) == 30

    # --- Audit controller/listener: kebocoran terdeteksi ---
    bus = EventBus()
    layar = [Controller(bus, f"layar-{i}") for i in range(5)]
    assert bus.jumlah_listener() == 10
    for c in layar:
        c.dispose()
    assert bus.jumlah_listener() == 0, "dispose bersih: tidak ada kebocoran"

    bocor = [ControllerBocor(bus) for _ in range(3)]  # layar ditutup tanpa dispose
    sisa = bus.jumlah_listener()
    kebocoran_terdeteksi = sisa > 0
    assert kebocoran_terdeteksi and sisa == 6

    print("489 Performa mobile (simulasi, TANPA emulator/profile mode)")
    print(f"  item total={TOTAL_ITEM} dirender malas={len(jendela)} "
          f"({ITEM_TERLIHAT} terlihat + {OVERSCAN}x2 overscan)")
    print(f"  biaya frame render-semua={biaya_semua:.1f}ms (~{fps_semua:.0f}fps, JANK) "
          f"vs render-malas={biaya_malas:.1f}ms (60fps) budget={BUDGET_FRAME_MS}ms")
    print(f"  frame jank dari 120: semua={jank_semua} malas={jank_malas}")
    print(f"  ukur nyata bangun data: 1000 item={t_semua:.2f}ms vs 30 item={t_malas:.3f}ms")
    print(f"  listener: 5 controller dispose -> sisa 0; 3 controller bocor -> sisa {sisa} (terdeteksi)")
    print("OK 489 render-malas dalam budget 16,7ms, kebocoran listener terdeteksi")


if __name__ == '__main__':
    main()
