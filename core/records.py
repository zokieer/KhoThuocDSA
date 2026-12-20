# Các bản ghi. Struct chỉ chứa dữ liệu, mọi thao tác là hàm nằm ngoài.
from types import SimpleNamespace as Struct

from core.dynamic_array import new_array, append
from core.linked_list import new_list


def make_batch(batch_id, med_id, expiry, qty, recalled=False):
    return Struct(id=batch_id, med_id=med_id, expiry=expiry, qty=qty, recalled=recalled)


def make_medicine(med_id, name):
    return Struct(id=med_id, name=name, batches=new_list())


# Phiếu xuất: các dòng (vị trí lô, số hộp đã lấy). Một lần bán có thể lấy từ nhiều lô.
def make_slip():
    return Struct(lines=new_array())


def add_line(slip, index, qty):
    append(slip.lines, Struct(index=index, qty=qty))
