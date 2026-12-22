# Đo bổ sung cho D5: bán (R1), hoàn tác (R2), tìm theo tên và thêm thuốc (R3). Đặt cạnh benchmark.py rồi chạy.
import random
import time

from core.dates import today
from core.warehouse import new_warehouse, sell_medicine, undo_last_slip, search_by_name, add_medicine, SUCCESS
from storage.sample_data import generate_data

for n in (10000, 100000):
    w, day = new_warehouse(), today()
    generate_data(w, n, day)
    rng = random.Random(1)
    meds = [w.medicines.data[rng.randrange(w.medicines.size)].id for _ in range(2000)]

    t = time.perf_counter()
    ok = 0
    for m in meds:
        ok += sell_medicine(w, m, 1, day) == SUCCESS
    sell = (time.perf_counter() - t) / len(meds) * 1e6

    t = time.perf_counter()
    for _ in range(ok):
        undo_last_slip(w)
    undo = (time.perf_counter() - t) / ok * 1e6

    t = time.perf_counter()
    for i in range(2000):
        search_by_name(w, ["para", "amo", "vit", "a", "ce"][i % 5])
    find = (time.perf_counter() - t) / 2000 * 1e6

    t = time.perf_counter()
    for i in range(200):
        add_medicine(w, f"A{i:04d}", f"aaa {i:04d}")  # tên đứng đầu: dời gần hết mảng tên
    front = (time.perf_counter() - t) / 200 * 1e6
    t = time.perf_counter()
    for i in range(200):
        add_medicine(w, f"Z{i:04d}", f"zzz {i:04d}")  # tên đứng cuối: gần như không phải dời
    back = (time.perf_counter() - t) / 200 * 1e6

    print(f"{n:>7} lô: bán 1 hộp {sell:.1f} µs | hoàn tác {undo:.1f} µs | "
          f"tìm tên {find:.1f} µs | thêm thuốc {back:.1f}–{front:.1f} µs")
