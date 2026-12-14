# Given an integer array nums, return an array answer such that answer[i] is equal to the product of all the elements of nums except nums[i].

# The product of any prefix or suffix of nums is guaranteed to fit in a 32-bit integer.

# You must write an algorithm that runs in O(n) time and without using the division operation.

# Example 1:

# Input: nums = [1,2,3,4]
# Output: [24,12,8,6]
# Example 2:

# Input: nums = [-1,1,0,-3,3]
# Output: [0,0,9,0,0]
 

# Constraints:

# 2 <= nums.length <= 105
# -30 <= nums[i] <= 30
# The input is generated such that answer[i] is guaranteed to fit in a 32-bit integer.
 
# Follow up: Can you solve the problem in O(1) extra space complexity? (The output array does not count as extra space for space complexity analysis.)

class Solution(object):
    def productExceptSelf0n(self, nums): # 0(n)
        prefix, suffix, answer = list(), list(), list()
        leftProduct, rightProduct = 1, 1

        for num in nums:
            prefix.append(leftProduct)
            leftProduct *= num

        for num in nums[::-1]:
            suffix.append(rightProduct)
            rightProduct *= num

        suffix.reverse()

        return [pref * suf for pref, suf in zip(prefix, suffix)]

    def productExceptSelf(self, nums): # 0(1)
        n = len(nums)
        answer = [1] * n
        left_product, right_product = 1, 1

        for i in range(n):
            answer[i] = left_product
            left_product *= nums[i]

        for i in range(n - 1, -1, -1):
            answer[i] *= right_product
            right_product *= nums[i]

        return answer

sol = Solution()
print(sol.productExceptSelf(nums=[1,2,3,4])) # output [24,12,8,6]
print(sol.productExceptSelf(nums=[-1,1,0,-3,3])) # output [0,0,9,0,0]

DONE = True
