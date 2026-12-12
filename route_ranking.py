
"""Merge Sort and Quick Sort for ranking route dictionaries."""


def merge_sort(items, key):
    """Return a new list sorted using Merge Sort."""

    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2

    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)

    result = []
    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):

        if left[left_index][key] <= right[right_index][key]:
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    result.extend(left[left_index:])
    result.extend(right[right_index:])

    return result


def quick_sort(items, key):
    """Return a new list sorted using Quick Sort."""

    result = list(items)

    def sort_range(low, high):
        if low >= high:
            return

        middle = (low + high) // 2

        candidates = [
            result[low][key],
            result[middle][key],
            result[high][key]
        ]

        pivot = sorted(candidates)[1]

        left = low
        right = high

        while left <= right:

            while result[left][key] < pivot:
                left += 1

            while result[right][key] > pivot:
                right -= 1

            if left <= right:
                result[left], result[right] = (
                    result[right],
                    result[left]
                )

                left += 1
                right -= 1

        if right - low < high - left:
            sort_range(low, right)
            sort_range(left, high)
        else:
            sort_range(left, high)
            sort_range(low, right)

    sort_range(0, len(result) - 1)

    return result
