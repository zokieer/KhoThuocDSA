# Danh sách liên kết đơn, luôn xếp theo khóa tăng dần. Mỗi loại thuốc có một danh sách lô.
from types import SimpleNamespace as Struct

from core.key import is_before, is_same


def new_list():
    return Struct(head=None)


def insert_sorted(lst, key):
    node = Struct(key=key, next=None)
    if lst.head is None or is_before(key, lst.head.key):
        node.next = lst.head
        lst.head = node
        return
    p = lst.head
    while p.next is not None and is_before(p.next.key, key):
        p = p.next
    node.next = p.next
    p.next = node


def remove_from_list(lst, key):
    if lst.head is None:
        return False
    if is_same(lst.head.key, key):
        lst.head = lst.head.next
        return True
    p = lst.head
    while p.next is not None and not is_same(p.next.key, key):
        p = p.next
    if p.next is None:
        return False
    p.next = p.next.next
    return True
