# Given a string s, find the length of the longest substring without duplicate characters.

# Example 1:

# Input:
# s = "abcabcbb"

# Output: 3
# Explanation: The answer is "abc", with the length of 3. Note that "bca" and "cab" are also correct answers.
# Example 2:

# Input:
# s = "bbbbb"

# Output: 1
# Explanation: The answer is "b", with the length of 1.
# Example 3:

# Input:
# s = "pwwkew"

# Output: 3
# Explanation: The answer is "wke", with the length of 3.
# Notice that the answer must be a substring, "pwke" is a subsequence and not a substring.

class Solution(object):
    def lengthOfLongestSubstring(self, s):
        max_length, left, char_set= 0, 0, set()

        for right in range(len(s)):
            while s[right] in char_set:
                char_set.remove(s[left])
                left += 1

            char_set.add(s[right])
            max_length = max(max_length, right - left + 1)

        return max_length

sol = Solution()
print(sol.lengthOfLongestSubstring(s = "abcabcbb")) # Output: 3
print(sol.lengthOfLongestSubstring(s = "bbbbb")) # Output: 1
print(sol.lengthOfLongestSubstring(s = "pwwkew")) # Output: 3

DONE = True
