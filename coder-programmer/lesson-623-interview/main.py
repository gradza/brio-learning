def subarray_terpanjang(nums, k):
    # sliding window: subarray berurutan terpanjang dengan jumlah <= k (angka positif)
    kiri = total = terbaik = 0
    for kanan, v in enumerate(nums):
        total += v
        while total > k:
            total -= nums[kiri]; kiri += 1
        terbaik = max(terbaik, kanan - kiri + 1)
    return terbaik
def brute(nums, k):
    return max((j - i + 1 for i in range(len(nums)) for j in range(i, len(nums))
                if sum(nums[i:j + 1]) <= k), default=0)
kasus = [([2, 1, 3, 1, 1, 2], 5), ([1, 1, 1], 2), ([5], 3), ([], 5)]
for nums, k in kasus:
    assert subarray_terpanjang(nums, k) == brute(nums, k), (nums, k)
print("623 PASS sliding window O(n) cocok brute force O(n^2) di semua kasus")
