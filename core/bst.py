# Cây tìm kiếm nhị phân theo khóa (hạn dùng, vị trí). Mọi thao tác tốn O(h), h là chiều cao cây.
from types import SimpleNamespace as Struct

from core.dynamic_array import new_array, append
from core.key import is_before, is_same


def new_tree():
    pass


def new_node(key):
    pass


def insert_tree(tree, key):
    pass


def contains(tree, key):
    pass


# Trả về gốc mới của nhánh sau khi xóa.
def remove_node(node, key):
    pass


def remove_tree(tree, key):
    pass


# Duyệt trái, nút, phải để ra đúng thứ tự. Không đi vào nhánh nằm hẳn ngoài [lo, hi].
def collect(node, lo, hi, result):
    pass


def range_tree(tree, lo, hi):
    pass
