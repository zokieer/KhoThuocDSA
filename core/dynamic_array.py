# Mảng động: đầy thì cấp mảng mới gấp đôi rồi chép sang.
# [None] * n chỉ dùng như một khối nhớ cố định n ô, không dùng append/insert/pop có sẵn của list.
from types import SimpleNamespace as Struct


def new_array(capacity=8):
    return Struct(data=[None] * capacity, size=0, capacity=capacity)


def grow(a):
    a.capacity *= 2
    bigger = [None] * a.capacity
    for i in range(a.size):
        bigger[i] = a.data[i]
    a.data = bigger


def append(a, x):
    if a.size == a.capacity:
        grow(a)
    a.data[a.size] = x
    a.size += 1


def insert_at(a, pos, x):
    if a.size == a.capacity:
        grow(a)
    for i in range(a.size, pos, -1):
        a.data[i] = a.data[i - 1]
    a.data[pos] = x
    a.size += 1


def remove_last(a):
    a.size -= 1
    x = a.data[a.size]
    a.data[a.size] = None
    return x
