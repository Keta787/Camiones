# sort_utils.py
def selection_sort_recursive(arr, start=0):
    """
    Selection sort recursivo.
    Funciona con listas de valores o listas de tuplas (usa comparación nativa).
    """
    n = len(arr)
    if start >= n - 1:
        return arr
    min_idx = start
    for i in range(start + 1, n):
        if arr[i] < arr[min_idx]:
            min_idx = i
    arr[start], arr[min_idx] = arr[min_idx], arr[start]
    return selection_sort_recursive(arr, start + 1)
