# Kiểm thử tự động: từng cấu trúc, rồi nghiệp vụ, rồi thao tác ngẫu nhiên, rồi lưu và nạp file.
import random
import shutil
import sys
import tempfile
from types import SimpleNamespace as Struct

from core.bst import new_tree, insert_tree, remove_tree, range_tree, build_tree, height_tree
from core.dates import add_days, parse_date
from core.dynamic_array import new_array, append, insert_at
from core.hash_table import new_hash, insert_hash, find_hash
from core.key import make_key, is_before, is_same
from core.linked_list import new_list, insert_sorted, remove_from_list
from core.merge_sort import merge_sort
from core.records import make_batch
from core.stack import new_stack, push, pop, is_empty
from core.warehouse import (SUCCESS, NOT_FOUND, DUPLICATE, INVALID, NOT_ENOUGH, RECALLED, EMPTY,
                            new_warehouse, on_shelf, key_of, add_medicine, add_batch, load_batches,
                            find_batch, find_expiring, search_by_name, stock_of, sell_medicine,
                            get_last_slip, undo_last_slip, recall_batch)
from storage.csv_files import load_files, save_files
from storage.sample_data import generate_data

TODAY = 20261216
rng = random.Random(2026)
log = Struct(passed=0, failed=0)


def check(name, ok):
    if ok:
        log.passed += 1
        print("  [ĐẠT]", name)
    else:
        log.failed += 1
        print("  [LỖI]", name)


# ----- Hàm phụ -----

def array_text(a):
    text = ""
    for i in range(a.size):
        text += f"{a.data[i]} "
    return text.strip()


def list_text(lst):
    text = ""
    p = lst.head
    while p is not None:
        text += f"{p.key.index} "
        p = p.next
    return text.strip()


def tree_text(tree):
    keys = range_tree(tree, 0, 99999999)
    text = ""
    for i in range(keys.size):
        text += f"{keys.data[i].expiry} "
    return text.strip()


def qty_of(w, batch_id):
    b = find_batch(w, batch_id)
    return -1 if b is None else b.qty


def is_listed(w, batch_id):
    found = find_expiring(w, 0, 99999999)
    for i in range(found.size):
        if found.data[i].id == batch_id:
            return True
    return False


# ----- Từng cấu trúc -----

def test_dates():
    print("Ngày tháng")
    check("Qua tháng 2 năm thường và năm nhuận",
          add_days(20270228, 1) == 20270301 and add_days(20280228, 1) == 20280229)
    check("Qua năm mới, cộng 30 ngày", add_days(20261231, 1) == 20270101 and add_days(20261216, 30) == 20270115)
    check("Đọc ngày đúng định dạng", parse_date("31/12/2026") == 20261231)
    check("Từ chối ngày không có thật hoặc sai định dạng",
          parse_date("31/02/2027") == -1 and parse_date("101/11/2026") == -1 and parse_date("abc") == -1)


def test_array():
    print("Mảng động")
    a = new_array()
    for i in range(1000):
        append(a, i * 2)
    ok = a.size == 1000 and a.capacity == 1024
    for i in range(a.size):
        ok = ok and a.data[i] == i * 2
    check("Thêm 1.000 phần tử, mảng tự nở và không mất dữ liệu", ok)
    b = new_array(2)
    append(b, 10)
    append(b, 30)
    insert_at(b, 1, 20)
    insert_at(b, 0, 5)
    insert_at(b, 4, 40)
    check("Chèn vào đầu, giữa và cuối", array_text(b) == "5 10 20 30 40")


def test_list():
    print("Danh sách liên kết")
    lst = new_list()
    for expiry, index in ((30, 0), (10, 1), (20, 2), (20, 3)):
        insert_sorted(lst, make_key(expiry, index))
    check("Chèn lộn xộn vẫn ra đúng thứ tự, trùng hạn thì lô nhập trước đứng trước", list_text(lst) == "1 2 3 0")
    ok = remove_from_list(lst, make_key(20, 2))
    ok = ok and remove_from_list(lst, make_key(10, 1))
    ok = ok and remove_from_list(lst, make_key(30, 0))
    check("Xóa ở giữa, ở đầu và ở cuối", ok and list_text(lst) == "3")
    check("Xóa khóa không có thì trả về False", not remove_from_list(lst, make_key(99, 9)))
    remove_from_list(lst, make_key(20, 3))
    check("Xóa trên danh sách rỗng", lst.head is None and not remove_from_list(lst, make_key(1, 1)))


def test_hash():
    print("Bảng băm")
    t = new_hash(3)
    for i in range(1000):
        insert_hash(t, f"K{i}", i)
    ok = t.size == 1000 and t.bucket_count >= 1000
    for i in range(1000):
        ok = ok and find_hash(t, f"K{i}") == i
    check("Thêm 1.000 mã từ bảng 3 ô, bảng tự nới và tìm lại được hết", ok)
    check("Tìm mã không có thì trả về -1", find_hash(t, "K1000") == -1)
    insert_hash(t, "K5", 555)
    check("Thêm lại mã đã có thì cập nhật, không tạo bản thứ hai", find_hash(t, "K5") == 555 and t.size == 1000)


def test_tree():
    print("Cây BST")
    tree = new_tree()
    for value in (50, 30, 70, 20, 40, 60, 80):
        insert_tree(tree, make_key(value, 0))
    check("Duyệt cây ra thứ tự tăng dần", tree_text(tree) == "20 30 40 50 60 70 80")
    found = range_tree(tree, 30, 60)
    check("Lấy khoảng 30 đến 60, tính cả hai đầu",
          found.size == 4 and found.data[0].expiry == 30 and found.data[3].expiry == 60)
    remove_tree(tree, make_key(20, 0))
    check("Xóa nút lá", tree_text(tree) == "30 40 50 60 70 80")
    remove_tree(tree, make_key(30, 0))
    check("Xóa nút có một con", tree_text(tree) == "40 50 60 70 80")
    remove_tree(tree, make_key(50, 0))
    check("Xóa nút gốc có hai con", tree_text(tree) == "40 60 70 80" and tree.size == 4)
    remove_tree(tree, make_key(999, 0))
    check("Xóa khóa không có thì cây giữ nguyên", tree_text(tree) == "40 60 70 80" and tree.size == 4)

    keys = new_array()
    for i in range(1000):
        append(keys, make_key(i, i))
    big = build_tree(keys)
    check("Dựng cây cân bằng 1.000 nút chỉ cao 10 tầng", big.size == 1000 and height_tree(big) == 10)


# So kết quả lọc của cây với cách quét cả mảng, trên dữ liệu có nhiều hạn dùng trùng nhau.
# Thử cả cây chèn lần lượt lẫn cây dựng cân bằng như lúc nạp file.
def test_tree_range():
    tree = new_tree()
    all_keys = new_array()
    for i in range(500):
        key = make_key(rng.randint(1, 60), i)
        append(all_keys, key)
        insert_tree(tree, key)
    merge_sort(all_keys)
    balanced = build_tree(all_keys)
    ok = True
    for _ in range(300):
        lo = rng.randint(0, 61)
        hi = rng.randint(lo, 62)
        for t in (tree, balanced):
            found = range_tree(t, lo, hi)
            k = 0
            for i in range(all_keys.size):
                key = all_keys.data[i]
                if lo <= key.expiry <= hi:
                    ok = ok and k < found.size and is_same(found.data[k], key)
                    k += 1
            ok = ok and k == found.size
    check("300 khoảng ngẫu nhiên, nhiều hạn dùng trùng nhau: cây chèn lần lượt và cây dựng cân bằng "
          "đều ra giống cách quét cả mảng", ok)


def test_sort():
    print("Merge sort")
    a = new_array()
    merge_sort(a)
    check("Mảng rỗng không bị lỗi", a.size == 0)
    for i in range(1000):
        append(a, make_key(rng.randint(1, 100), i))
    merge_sort(a)
    ok = True
    for i in range(1, a.size):
        ok = ok and is_before(a.data[i - 1], a.data[i])
    check("Sắp xếp 1.000 khóa có nhiều hạn dùng trùng nhau", ok)


def test_names():
    print("Tìm nhị phân theo tên")
    w = new_warehouse()
    add_medicine(w, "T1", "Paracetamol")
    add_medicine(w, "T2", "Amoxicillin")
    add_medicine(w, "T3", "Pantoprazole")
    add_medicine(w, "T4", "Panadol")
    found = search_by_name(w, "PAN")
    check('Gõ "PAN" ra Panadol và Pantoprazole',
          found.size == 2 and found.data[0].id == "T4" and found.data[1].id == "T3")
    check("Gõ đủ cả tên thuốc vẫn tìm ra thuốc đó", search_by_name(w, "Panadol").size == 1)
    check("Không có tên nào khớp", search_by_name(w, "z").size == 0)


def test_stack():
    print("Stack")
    s = new_stack()
    for i in range(20):
        push(s, i)
    ok = True
    for i in range(19, -1, -1):
        ok = ok and pop(s) == i
    check("Vào sau ra trước", ok and is_empty(s))


# ----- Nghiệp vụ -----

def test_warehouse():
    print("Nghiệp vụ kho")
    w = new_warehouse()
    add_medicine(w, "T1", "Paracetamol")
    add_medicine(w, "T2", "Amoxicillin")
    add_batch(w, make_batch("L1", "T1", 20270301, 20))
    add_batch(w, make_batch("L2", "T1", 20270115, 30))
    add_batch(w, make_batch("L3", "T1", 20261201, 99))  # đã quá hạn
    add_batch(w, make_batch("L4", "T2", 20270101, 10))
    check("Từ chối lô trùng mã", add_batch(w, make_batch("L1", "T1", 20270301, 5)) == DUPLICATE)
    check("Từ chối lô của thuốc không có trong danh mục",
          add_batch(w, make_batch("L9", "T9", 20270301, 5)) == NOT_FOUND)
    check("Từ chối mã hoặc tên có dấu phẩy, vì dữ liệu lưu ra file CSV",
          add_medicine(w, "T5", "Thuốc, ho") == INVALID
          and add_batch(w, make_batch("L,5", "T1", 20270301, 5)) == INVALID)

    sold = sell_medicine(w, "T1", 35, TODAY)
    check("Bán 35 hộp: lấy hết 30 hộp của lô hết hạn trước rồi mới lấy 5 hộp của lô sau",
          sold == SUCCESS and qty_of(w, "L2") == 0 and qty_of(w, "L1") == 15)
    check("Không đụng đến lô đã quá hạn", qty_of(w, "L3") == 99)
    check("Lô bán hết rời khỏi danh sách sắp hết hạn nhưng vẫn tra được theo mã",
          not is_listed(w, "L2") and qty_of(w, "L2") == 0)
    check("Không đủ hàng còn hạn thì không trừ hộp nào",
          sell_medicine(w, "T1", 16, TODAY) == NOT_ENOUGH and qty_of(w, "L1") == 15)

    undo_last_slip(w)
    check("Hoàn tác trả hàng về đúng hai lô cũ",
          qty_of(w, "L2") == 30 and qty_of(w, "L1") == 20 and is_listed(w, "L2"))
    check("Hết phiếu thì không hoàn tác được nữa", undo_last_slip(w) == EMPTY)

    sell_medicine(w, "T1", 30, TODAY)  # bán hết lô L2
    recall_batch(w, "L2")
    undo_last_slip(w)
    check("Hoàn tác sau khi lô đã bị thu hồi: hàng trả về lô nhưng lô không lên kệ lại",
          qty_of(w, "L2") == 30 and not is_listed(w, "L2"))
    check("Không bán lô đã thu hồi",
          sell_medicine(w, "T1", 21, TODAY) == NOT_ENOUGH and sell_medicine(w, "T1", 20, TODAY) == SUCCESS)
    check("Thu hồi lần hai hoặc thu hồi mã không có thì báo lỗi",
          recall_batch(w, "L2") == RECALLED and recall_batch(w, "L999") == NOT_FOUND)

    add_batch(w, make_batch("L5", "T2", TODAY, 3))
    check("Lô hết hạn đúng hôm nay vẫn tính là còn hạn và được bán trước",
          stock_of(w, "T2", TODAY) == 13 and sell_medicine(w, "T2", 2, TODAY) == SUCCESS
          and qty_of(w, "L5") == 1 and qty_of(w, "L4") == 10)
    add_batch(w, make_batch("L6", "T2", 20270601, 0))
    check("Lô nhập với 0 hộp vẫn tra được theo mã nhưng không lên kệ",
          qty_of(w, "L6") == 0 and not is_listed(w, "L6"))


# File đã xếp sẵn theo hạn dùng là trường hợp xấu nhất của cây BST.
def test_sorted_file():
    w = new_warehouse()
    add_medicine(w, "T1", "Paracetamol")
    source = new_array()
    expiry = 20270101
    for i in range(1, 1001):
        append(source, make_batch(f"L{i}", "T1", expiry, 10))
        expiry = add_days(expiry, 1)
    skipped = load_batches(w, source)
    check("Nạp 1.000 lô đã xếp sẵn theo hạn dùng, cây vẫn chỉ cao 10 tầng",
          skipped == 0 and w.tree.size == 1000 and height_tree(w.tree) == 10)


# So bảng băm, cây và danh sách với cách làm ngây thơ là quét cả mảng.
def is_consistent(w):
    ok = True
    expected = new_array()
    for i in range(w.batches.size):
        ok = ok and find_hash(w.batch_table, w.batches.data[i].id) == i
        if on_shelf(w.batches.data[i]):
            append(expected, key_of(w, i))
    merge_sort(expected)

    actual = range_tree(w.tree, 0, 99999999)
    if actual.size != expected.size or w.tree.size != expected.size:
        return False
    for i in range(expected.size):
        ok = ok and is_same(expected.data[i], actual.data[i])

    in_lists = 0
    for m in range(w.medicines.size):
        med = w.medicines.data[m]
        p = med.batches.head
        while p is not None:
            b = w.batches.data[p.key.index]
            ok = ok and b.med_id == med.id and on_shelf(b)
            ok = ok and (p.next is None or is_before(p.key, p.next.key))
            in_lists += 1
            p = p.next
    return ok and in_lists == expected.size


# Lô mà cách làm ngây thơ sẽ chọn để bán trước.
def earliest_by_scan(w, med_id, day):
    best = -1
    for i in range(w.batches.size):
        b = w.batches.data[i]
        if b.med_id == med_id and on_shelf(b) and b.expiry >= day:
            if best == -1 or is_before(key_of(w, i), key_of(w, best)):
                best = i
    return "" if best == -1 else w.batches.data[best].id


def test_random():
    print("Thao tác ngẫu nhiên")
    w = new_warehouse()
    for i in range(1, 11):
        add_medicine(w, f"T{i}", f"Thuốc {i}")
    consistent = True
    earliest_first = True
    for step in range(1, 3001):
        action = rng.randint(1, 10)
        med_id = f"T{rng.randint(1, 10)}"
        if action <= 4:
            expiry = add_days(20261120, rng.randint(0, 300))
            add_batch(w, make_batch(f"L{step}", med_id, expiry, rng.randint(1, 50)))
        elif action <= 8:
            expected = earliest_by_scan(w, med_id, TODAY)
            if sell_medicine(w, med_id, rng.randint(1, 120), TODAY) == SUCCESS:
                earliest_first = earliest_first and get_last_slip(w).data[0].id == expected
        elif action == 9:
            undo_last_slip(w)
        elif w.batches.size > 0:
            recall_batch(w, w.batches.data[rng.randint(0, w.batches.size - 1)].id)
        if step % 50 == 0:
            consistent = consistent and is_consistent(w)
    check("Sau 3.000 thao tác, bảng băm, cây và danh sách vẫn khớp với mảng", consistent)
    check("Lần bán nào cũng lấy đúng lô hết hạn sớm nhất", earliest_first)
    while undo_last_slip(w) == SUCCESS:
        pass
    check("Hoàn tác hết mọi phiếu, dữ liệu vẫn khớp", is_consistent(w))


def test_files():
    print("Lưu và nạp file")
    folder = tempfile.mkdtemp()
    w = new_warehouse()
    generate_data(w, 500, TODAY)
    recall_batch(w, "L000007")
    first = w.batches.data[0]
    sell_medicine(w, first.med_id, first.qty, TODAY)
    saved = save_files(w, folder)

    copy = new_warehouse()
    loaded, skipped = load_files(copy, folder)
    same = skipped == 0 and copy.batches.size == w.batches.size and copy.medicines.size == w.medicines.size
    if same:
        for i in range(w.batches.size):
            a = w.batches.data[i]
            b = copy.batches.data[i]
            same = same and a.id == b.id and a.med_id == b.med_id and a.expiry == b.expiry
            same = same and a.qty == b.qty and a.recalled == b.recalled
    check("Ghi ra file rồi nạp lại, dữ liệu giống hệt", saved and loaded and same)
    check("Các cấu trúc dựng lại từ file đều khớp nhau", is_consistent(copy))
    shutil.rmtree(folder)


# File có BOM, xuống dòng kiểu Windows và nhiều dòng sai: dòng sai bị bỏ qua và đếm đúng.
def test_bad_file():
    folder = tempfile.mkdtemp()
    files = (
        ("medicines.csv", "id,name\nT001,Paracetamol 500mg\nT002,Amoxicillin\nT001,Trùng mã\n,Không mã\n"
                          "T003,\nT004\n\n"),
        ("batches.csv", "id,med_id,expiry,qty,recalled\nL1,T001,20270101,10,0\nL1,T001,20270101,10,0\n"
                        "L2,T999,20270101,10,0\nL3,T001,20270231,10,0\nL4,T001,20270101,-5,0\nL5,T001,abc,10,0\n"
                        "L6\nL7,T002,20270301,0,0\nL8,T002,20270201,25,1\nL9,T002,20270401,7\n"),
    )
    for name, content in files:
        with open(f"{folder}/{name}", "w", encoding="utf-8-sig", newline="\r\n") as f:
            f.write(content)
    w = new_warehouse()
    loaded, skipped = load_files(w, folder)
    check("Bỏ qua đúng 10 dòng sai, nạp đủ các dòng đúng",
          loaded and skipped == 10 and w.medicines.size == 2 and w.batches.size == 4 and w.tree.size == 2
          and is_consistent(w))
    shutil.rmtree(folder)


# Chạy toàn bộ kiểm thử. Trả về số kiểm thử bị lỗi.
def run_tests():
    log.passed = 0
    log.failed = 0
    test_dates()
    test_array()
    test_list()
    test_hash()
    test_tree()
    test_tree_range()
    test_sort()
    test_names()
    test_stack()
    test_warehouse()
    test_sorted_file()
    test_random()
    test_files()
    test_bad_file()
    print(f"Kết quả: {log.passed} đạt, {log.failed} lỗi.")
    return log.failed


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if run_tests() > 0 else 0)
