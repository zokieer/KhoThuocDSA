# Stack trên mảng động: thêm và lấy đều ở cuối mảng.
from core.dynamic_array import new_array, append, remove_last


def new_stack():
    return new_array()


def push(s, x):
    append(s, x)


def pop(s):
    return remove_last(s)


def top(s):
    return s.data[s.size - 1]


def is_empty(s):
    return s.size == 0
