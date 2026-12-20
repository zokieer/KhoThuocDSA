# Nghiệp vụ kho thuốc: nơi ghép các cấu trúc dữ liệu lại với nhau.
# Mỗi lô chỉ lưu một lần trong mảng batches. Bảng băm, cây và danh sách chỉ giữ vị trí của lô.
from types import SimpleNamespace as Struct

from core.bst import new_tree, insert_tree, remove_tree, range_tree, build_tree
from core.dates import is_valid_date
from core.dynamic_array import new_array, append
from core.hash_table import new_hash, find_hash, insert_hash
from core.key import make_key
from core.linked_list import insert_sorted, remove_from_list
from core.merge_sort import merge_sort
from core.name_index import new_names, insert_name, lower_bound
from core.records import make_batch, make_medicine, make_slip, add_line
from core.stack import new_stack, push, pop, top, is_empty

SUCCESS = "SUCCESS"
NOT_FOUND = "NOT_FOUND"
DUPLICATE = "DUPLICATE"
INVALID = "INVALID"
NOT_ENOUGH = "NOT_ENOUGH"
RECALLED = "RECALLED"
EMPTY = "EMPTY"


def new_warehouse():
    return Struct(
        batches=new_array(),      # mọi lô từng nhập kho
        medicines=new_array(),    # danh mục thuốc
        batch_table=new_hash(),   # mã lô -> vị trí trong batches
        med_table=new_hash(),     # mã thuốc -> vị trí trong medicines
        tree=new_tree(),          # các lô còn trên kệ, xếp theo hạn dùng
        names=new_names(),        # tên thuốc theo ABC
        slips=new_stack(),        # phiếu xuất đã lập, để hoàn tác
    )


# ----- Giữ các cấu trúc khớp nhau -----

# Lô còn trên kệ thì có mặt ở cả cây lẫn danh sách của thuốc đó, ngược lại thì không có ở đâu.
def on_shelf(b):
    return b.qty > 0 and not b.recalled


def key_of(w, index):
    return make_key(w.batches.data[index].expiry, index)


def medicine_of(w, index):
    return w.medicines.data[find_hash(w.med_table, w.batches.data[index].med_id)]


def link_batch(w, index):
    insert_tree(w.tree, key_of(w, index))
    insert_sorted(medicine_of(w, index).batches, key_of(w, index))


def unlink_batch(w, index):
    remove_tree(w.tree, key_of(w, index))
    remove_from_list(medicine_of(w, index).batches, key_of(w, index))


# ----- Nhập dữ liệu -----

def valid_text(s):
    return s != "" and "," not in s


def add_medicine(w, med_id, name):
    if not valid_text(med_id) or not valid_text(name):
        return INVALID
    if find_hash(w.med_table, med_id) != -1:
        return DUPLICATE
    insert_hash(w.med_table, med_id, w.medicines.size)
    insert_name(w.names, name, w.medicines.size)
    append(w.medicines, make_medicine(med_id, name))
    return SUCCESS


# Kiểm tra rồi cất lô vào mảng và bảng băm, chưa đưa lên cây và danh sách.
def store_batch(w, b):
    if not valid_text(b.id) or b.qty < 0 or not is_valid_date(b.expiry):
        return INVALID
    if find_hash(w.med_table, b.med_id) == -1:
        return NOT_FOUND
    if find_hash(w.batch_table, b.id) != -1:
        return DUPLICATE
    insert_hash(w.batch_table, b.id, w.batches.size)
    append(w.batches, b)
    return SUCCESS


def add_batch(w, b):
    status = store_batch(w, b)
    if status == SUCCESS and on_shelf(b):
        link_batch(w, w.batches.size - 1)
    return status


# Nạp hàng loạt lúc khởi động, chỉ gọi khi kho chưa có lô nào. Trả về số lô bị bỏ qua.
# Sắp xếp một lần rồi dựng cây cân bằng, vì chèn lần lượt dữ liệu đã có thứ tự sẽ làm cây lệch.
def load_batches(w, source):
    skipped = 0
    keys = new_array()
    for i in range(source.size):
        b = source.data[i]
        if store_batch(w, b) != SUCCESS:
            skipped += 1
        elif on_shelf(b):
            append(keys, key_of(w, w.batches.size - 1))
    merge_sort(keys)
    w.tree = build_tree(keys)
    for i in range(keys.size - 1, -1, -1):  # hạn muộn nhất trước, nên lần nào cũng chèn vào đầu danh sách
        insert_sorted(medicine_of(w, keys.data[i].index).batches, keys.data[i])
    return skipped


# ----- Tra cứu -----

# MC1: tìm đúng một lô theo mã bằng bảng băm.
def find_batch(w, batch_id):
    index = find_hash(w.batch_table, batch_id)
    return None if index == -1 else w.batches.data[index]


# MC2: các lô hết hạn trong [lo, hi], hạn gần nhất đứng trước, lấy từ cây.
def find_expiring(w, lo, hi):
    keys = range_tree(w.tree, lo, hi)
    result = new_array()
    for i in range(keys.size):
        append(result, w.batches.data[keys.data[i].index])
    return result


# Các tên cùng phần đầu nằm liền nhau, nên tìm tên đầu tiên rồi đi tiếp.
def search_by_name(w, prefix):
    prefix = prefix.lower()
    result = new_array()
    i = lower_bound(w.names, prefix)
    while i < w.names.size and w.names.data[i].name.startswith(prefix):
        append(result, w.medicines.data[w.names.data[i].index])
        i += 1
    return result


def name_of(w, med_id):
    m = find_hash(w.med_table, med_id)
    return "" if m == -1 else w.medicines.data[m].name


# Tổng số hộp còn hạn của một loại thuốc.
def stock_of(w, med_id, day):
    m = find_hash(w.med_table, med_id)
    if m == -1:
        return 0
    total = 0
    p = w.medicines.data[m].batches.head
    while p is not None:
        if p.key.expiry >= day:
            total += w.batches.data[p.key.index].qty
        p = p.next
    return total


# ----- Bán, hoàn tác, thu hồi -----

# Bán ở quầy: lấy hàng từ lô hết hạn sớm nhất, bỏ qua lô đã quá hạn. Không đủ hàng thì không đổi gì.
# Bán xong thì cất phiếu xuất vào stack để hoàn tác được.
def sell_medicine(w, med_id, qty, day):
    m = find_hash(w.med_table, med_id)
    if m == -1:
        return NOT_FOUND
    if qty <= 0:
        return INVALID
    if stock_of(w, med_id, day) < qty:
        return NOT_ENOUGH
    slip = make_slip()
    need = qty
    p = w.medicines.data[m].batches.head
    while need > 0:
        nxt = p.next  # nhớ nút kế trước, vì p có thể bị gỡ khỏi danh sách
        index = p.key.index
        left = w.batches.data[index].qty
        if p.key.expiry >= day:
            taken = min(left, need)
            if taken == left:
                unlink_batch(w, index)  # lô hết hàng thì rời khỏi kệ
            w.batches.data[index].qty = left - taken
            add_line(slip, index, taken)
            need -= taken
        p = nxt
    push(w.slips, slip)
    return SUCCESS


# Phiếu xuất gần nhất đã lấy từ những lô nào. qty của kết quả là số hộp đã lấy.
def get_last_slip(w):
    result = new_array()
    if is_empty(w.slips):
        return result
    lines = top(w.slips).lines
    for i in range(lines.size):
        b = w.batches.data[lines.data[i].index]
        append(result, make_batch(b.id, b.med_id, b.expiry, lines.data[i].qty, b.recalled))
    return result


def undo_last_slip(w):
    if is_empty(w.slips):
        return EMPTY
    slip = pop(w.slips)
    for i in range(slip.lines.size):
        line = slip.lines.data[i]
        b = w.batches.data[line.index]
        was_on_shelf = on_shelf(b)
        b.qty += line.qty
        if not was_on_shelf and on_shelf(b):  # có hàng trở lại thì lên kệ, lô đã thu hồi thì không
            link_batch(w, line.index)
    return SUCCESS


# Cây không tìm được theo mã, bảng băm không có thứ tự, nên dùng cả hai:
# bảng băm tìm ra lô, rồi gỡ lô khỏi cây và danh sách.
def recall_batch(w, batch_id):
    index = find_hash(w.batch_table, batch_id)
    if index == -1:
        return NOT_FOUND
    b = w.batches.data[index]
    if b.recalled:
        return RECALLED
    if on_shelf(b):
        unlink_batch(w, index)
    b.recalled = True
    return SUCCESS
