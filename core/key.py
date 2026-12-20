# Khóa của cây và danh sách liên kết: (hạn dùng, vị trí của lô trong mảng).
from types import SimpleNamespace as Struct


def make_key(expiry, index):
    return Struct(expiry=expiry, index=index)


# Hết hạn sớm hơn thì đứng trước. Trùng hạn thì lô nhập trước đứng trước,
# nên không bao giờ có hai khóa bằng nhau.
def is_before(a, b):
    if a.expiry != b.expiry:
        return a.expiry < b.expiry
    return a.index < b.index


def is_same(a, b):
    return a.expiry == b.expiry and a.index == b.index
