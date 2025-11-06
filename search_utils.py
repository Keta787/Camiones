# search_utils.py
def binary_search_recursive(sorted_list, target, low=0, high=None):
    """Búsqueda binaria recursiva sobre lista de strings (capitalizados)."""
    if high is None:
        high = len(sorted_list) - 1
    target = target.strip().capitalize()
    if low > high:
        return False
    mid = (low + high) // 2
    if sorted_list[mid] == target:
        return True
    elif sorted_list[mid] < target:
        return binary_search_recursive(sorted_list, target, mid + 1, high)
    else:
        return binary_search_recursive(sorted_list, target, low, mid - 1)

def linear_search(lst, target):
    """Búsqueda lineal (útil para pequeñas listas o cuando no están ordenadas)."""
    target = target.strip().capitalize()
    for x in lst:
        if x == target:
            return True
    return False
