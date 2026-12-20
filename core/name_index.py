# Danh mục tên thuốc: mảng động luôn xếp theo ABC, tra bằng tìm nhị phân.
from types import SimpleNamespace as Struct

from core.dynamic_array import new_array, insert_at


def new_names():
    return new_array()


# Vị trí đầu tiên có tên lớn hơn hoặc bằng text.
def lower_bound(names, text):
    left, right = 0, names.size
    while left < right:
        mid = (left + right) // 2
        if names.data[mid].name < text:
            left = mid + 1
        else:
            right = mid
    return left


# Tìm đúng chỗ rồi dời các tên phía sau sang phải, như một bước của insertion sort.
def insert_name(names, name, index):
    name = name.lower()
    insert_at(names, lower_bound(names, name), Struct(name=name, index=index))
