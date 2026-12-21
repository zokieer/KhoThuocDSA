# Tầng lưu trữ: chỉ đọc file CSV lúc mở và ghi lại lúc thoát, không trả lời truy vấn.
import os

from core.dynamic_array import new_array, append
from core.records import make_batch
from core.warehouse import SUCCESS, add_medicine, load_batches

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def to_int(text):
    try:
        return int(text)
    except ValueError:
        return -1


# Đọc các dòng sau dòng tiêu đề, mỗi dòng tách theo dấu phẩy.
def read_rows(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            if line.strip() != "":
                rows.append(line.strip().split(","))
    return rows


# Trả về (đọc được hay không, số dòng bị bỏ qua vì sai dữ liệu).
def load_files(w, folder=DATA_DIR):
    med_path = os.path.join(folder, "medicines.csv")
    batch_path = os.path.join(folder, "batches.csv")
    if not os.path.exists(med_path) or not os.path.exists(batch_path):
        return False, 0

    skipped = 0
    for row in read_rows(med_path):
        if len(row) < 2 or add_medicine(w, row[0], row[1]) != SUCCESS:
            skipped += 1

    source = new_array()
    for row in read_rows(batch_path):
        if len(row) < 4:
            skipped += 1
        else:
            recalled = len(row) > 4 and row[4] == "1"
            append(source, make_batch(row[0], row[1], to_int(row[2]), to_int(row[3]), recalled))
    skipped += load_batches(w, source)
    return True, skipped


def save_files(w, folder=DATA_DIR):
    try:
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "medicines.csv"), "w", encoding="utf-8-sig") as f:
            f.write("id,name\n")
            for i in range(w.medicines.size):
                m = w.medicines.data[i]
                f.write(f"{m.id},{m.name}\n")
        with open(os.path.join(folder, "batches.csv"), "w", encoding="utf-8-sig") as f:
            f.write("id,med_id,expiry,qty,recalled\n")
            for i in range(w.batches.size):
                b = w.batches.data[i]
                f.write(f"{b.id},{b.med_id},{b.expiry},{b.qty},{1 if b.recalled else 0}\n")
        return True
    except OSError:
        return False
