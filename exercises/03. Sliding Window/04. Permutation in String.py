# Given two strings s1 and s2, return true if s2 contains a permutation of s1, or false otherwise.

# In other words, return true if one of s1's permutations is the substring of s2.

# Example 1:

# Input: s1 = "ab", s2 = "eidbaooo"
# Output: true
# Explanation: s2 contains one permutation of s1 ("ba").
# Example 2:

# Input: s1 = "ab", s2 = "eidboaoo"
# Output: false

from collections import Counter

class Solution(object):
    def checkInclusion(self, s1, s2):
        target_length = len(s1)

        if target_length > len(s2):
            return False

        target_freq = Counter(s1)
        window_chars = list()
        window_freq = Counter()

        for char in s2:
            window_chars.append(char)
            window_freq[char] += 1

            if len(window_chars) > target_length:
                removed_char = window_chars.pop(0)
                window_freq[removed_char] -= 1

                if window_freq[removed_char] == 0:
                    del window_freq[removed_char]

            if window_freq == target_freq:
                return True

        return False
    
sol = Solution()
print(sol.checkInclusion(s1 = "ab", s2 = "eidbaooo")) # Output: true
print(sol.checkInclusion(s1 = "ab", s2 = "eidboaoo")) # Output: false
print(sol.checkInclusion(s1 = "adc", s2 = "dcda")) # Output: true

DONE = True
