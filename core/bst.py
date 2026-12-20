# Cây tìm kiếm nhị phân theo khóa (hạn dùng, vị trí). Mọi thao tác tốn O(h), h là chiều cao cây.
from types import SimpleNamespace as Struct

from core.dynamic_array import new_array, append
from core.key import is_before, is_same


def new_tree():
    return Struct(root=None, size=0)


def new_node(key):
    return Struct(key=key, left=None, right=None)


def insert_tree(tree, key):
    tree.size += 1
    if tree.root is None:
        tree.root = new_node(key)
        return
    p = tree.root
    while True:
        if is_before(key, p.key):
            if p.left is None:
                p.left = new_node(key)
                return
            p = p.left
        else:
            if p.right is None:
                p.right = new_node(key)
                return
            p = p.right


def contains(tree, key):
    p = tree.root
    while p is not None:
        if is_same(key, p.key):
            return True
        p = p.left if is_before(key, p.key) else p.right
    return False


# Trả về gốc mới của nhánh sau khi xóa.
def remove_node(node, key):
    if node is None:
        return None
    if is_before(key, node.key):
        node.left = remove_node(node.left, key)
    elif is_before(node.key, key):
        node.right = remove_node(node.right, key)
    elif node.left is None:
        return node.right
    elif node.right is None:
        return node.left
    else:
        smallest = node.right
        while smallest.left is not None:
            smallest = smallest.left
        node.key = smallest.key
        node.right = remove_node(node.right, smallest.key)
    return node


def remove_tree(tree, key):
    if contains(tree, key):
        tree.root = remove_node(tree.root, key)
        tree.size -= 1


# Duyệt trái, nút, phải để ra đúng thứ tự. Không đi vào nhánh nằm hẳn ngoài [lo, hi].
def collect(node, lo, hi, result):
    if node is None:
        return
    expiry = node.key.expiry
    if expiry >= lo:
        collect(node.left, lo, hi, result)
    if lo <= expiry <= hi:
        append(result, node.key)
    if expiry <= hi:
        collect(node.right, lo, hi, result)


def range_tree(tree, lo, hi):
    result = new_array()
    collect(tree.root, lo, hi, result)
    return result


# Dựng cây cân bằng từ mảng đã sắp xếp: phần tử giữa làm gốc, hai nửa làm hai nhánh.
def build_node(keys, left, right):
    if left > right:
        return None
    mid = (left + right) // 2
    node = new_node(keys[mid])
    node.left = build_node(keys, left, mid - 1)
    node.right = build_node(keys, mid + 1, right)
    return node


def build_tree(sorted_keys):
    tree = new_tree()
    tree.root = build_node(sorted_keys.data, 0, sorted_keys.size - 1)
    tree.size = sorted_keys.size
    return tree


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


def height_tree(tree):
    return height(tree.root)
