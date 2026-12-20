# Bảng băm: mã (chuỗi) -> vị trí trong mảng. Các mã rơi vào cùng một ô được nối thành danh sách liên kết.
from types import SimpleNamespace as Struct


def new_hash(bucket_count=101):
    return Struct(buckets=[None] * bucket_count, bucket_count=bucket_count, size=0)


def hash_key(key, bucket_count):
    h = 0
    for c in key:
        h = (h * 31 + ord(c)) % bucket_count
    return h


def find_hash(t, key):
    p = t.buckets[hash_key(key, t.bucket_count)]
    while p is not None:
        if p.key == key:
            return p.value
        p = p.next
    return -1


def insert_hash(t, key, value):
    i = hash_key(key, t.bucket_count)
    p = t.buckets[i]
    while p is not None:
        if p.key == key:
            p.value = value
            return
        p = p.next
    if t.size >= t.bucket_count:
        grow_hash(t)
        i = hash_key(key, t.bucket_count)
    t.buckets[i] = Struct(key=key, value=value, next=t.buckets[i])
    t.size += 1


# Trung bình mỗi ô đã có một mã thì nới bảng gấp đôi và chia lại các nút.
def grow_hash(t):
    count = t.bucket_count * 2 + 1
    buckets = [None] * count
    for i in range(t.bucket_count):
        p = t.buckets[i]
        while p is not None:
            nxt = p.next
            j = hash_key(p.key, count)
            p.next = buckets[j]
            buckets[j] = p
            p = nxt
    t.buckets = buckets
    t.bucket_count = count


def longest_chain(t):
    longest = 0
    for i in range(t.bucket_count):
        length = 0
        p = t.buckets[i]
        while p is not None:
            length += 1
            p = p.next
        longest = max(longest, length)
    return longest
