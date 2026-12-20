# Merge sort: chia đôi, sắp xếp hai nửa bằng đệ quy rồi trộn lại. Luôn tốn O(n log n).
from core.key import is_before


def merge_sort(arr):
    sort_part(arr.data, 0, arr.size - 1)


def sort_part(a, left, right):
    if left >= right:
        return
    mid = (left + right) // 2
    sort_part(a, left, mid)
    sort_part(a, mid + 1, right)
    merge(a, left, mid, right)


def merge(a, left, mid, right):
    temp = [None] * (right - left + 1)
    i, j, k = left, mid + 1, 0
    while i <= mid and j <= right:
        if is_before(a[j], a[i]):
            temp[k] = a[j]
            j += 1
        else:
            temp[k] = a[i]
            i += 1
        k += 1
    while i <= mid:
        temp[k] = a[i]
        i += 1
        k += 1
    while j <= right:
        temp[k] = a[j]
        j += 1
        k += 1
    for k in range(right - left + 1):
        a[left + k] = temp[k]
