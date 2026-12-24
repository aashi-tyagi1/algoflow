"""
AlgoFlow Database Seed Script
Populates 24 curated DSA problems with test cases, starter code, and hint metadata.
Run with: python -m app.scripts.seed_db
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.core.database import AsyncSessionLocal, engine, Base
import app.models  # noqa: F401
from app.core.security import hash_password

PROBLEMS = [
    # ── Arrays ──────────────────────────────────────────────────────
    {
        "title": "Two Sum",
        "slug": "two-sum",
        "difficulty": "easy",
        "topic_tags": ["arrays", "hashing"],
        "statement": """Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`.

You may assume that each input would have exactly one solution, and you may not use the same element twice.

You can return the answer in any order.

**Example 1:**
```
Input: nums = [2,7,11,15], target = 9
Output: [0,1]
Explanation: nums[0] + nums[1] = 2 + 7 = 9
```

**Example 2:**
```
Input: nums = [3,2,4], target = 6
Output: [1,2]
```""",
        "constraints": "2 <= nums.length <= 10^4\n-10^9 <= nums[i] <= 10^9\n-10^9 <= target <= 10^9\nOnly one valid answer exists.",
        "examples": [{"input": "nums = [2,7,11,15], target = 9", "output": "[0,1]"}, {"input": "nums = [3,2,4], target = 6", "output": "[1,2]"}],
        "hints_meta": {
            "level_1": "Think about what information you need to remember as you scan through the array.",
            "level_2": "For each number, you need to quickly check if its 'complement' has appeared before. What data structure gives O(1) lookup?",
            "level_3": "Use a hash map. For each nums[i], check if (target - nums[i]) is in the map. If yes, return both indices. If no, store nums[i] -> i in the map.",
            "level_4": "unordered_map<int,int> seen;\nfor(int i = 0; i < n; i++) {\n  int complement = target - nums[i];\n  if(seen.count(complement)) return {seen[complement], i};\n  seen[nums[i]] = i;\n}",
            "level_5": "Complete solution: Use unordered_map to store value->index mappings. For each element, check if complement exists. Time: O(n), Space: O(n).",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <unordered_map>\nusing namespace std;\n\nclass Solution {\npublic:\n    vector<int> twoSum(vector<int>& nums, int target) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def twoSum(self, nums: list[int], target: int) -> list[int]:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "4\n2 7 11 15\n9", "expected": "0 1", "is_hidden": False, "label": "Basic case"},
            {"input": "3\n3 2 4\n6", "expected": "1 2", "is_hidden": False, "label": "Middle elements"},
            {"input": "2\n3 3\n6", "expected": "0 1", "is_hidden": True, "label": "Duplicate values"},
            {"input": "5\n1 2 3 4 5\n9", "expected": "3 4", "is_hidden": True, "label": "Last two"},
            {"input": "2\n-1 -2\n-3", "expected": "0 1", "is_hidden": True, "label": "Negative numbers", "is_edge_case": True},
        ],
    },
    {
        "title": "Best Time to Buy and Sell Stock",
        "slug": "best-time-to-buy-and-sell-stock",
        "difficulty": "easy",
        "topic_tags": ["arrays", "dynamic_programming"],
        "statement": """You are given an array `prices` where `prices[i]` is the price of a given stock on the `ith` day.

You want to maximize your profit by choosing a single day to buy one stock and choosing a different day in the future to sell that stock.

Return the maximum profit you can achieve from this transaction. If you cannot achieve any profit, return 0.

**Example:**
```
Input: prices = [7,1,5,3,6,4]
Output: 5
Explanation: Buy on day 2 (price=1) and sell on day 5 (price=6)
```""",
        "constraints": "1 <= prices.length <= 10^5\n0 <= prices[i] <= 10^4",
        "examples": [{"input": "prices = [7,1,5,3,6,4]", "output": "5"}],
        "hints_meta": {
            "level_1": "You need to buy before you sell. As you scan, what two values do you care about?",
            "level_2": "Track the minimum price seen so far. At each step, compute what profit you'd make if you sold today.",
            "level_3": "min_price = INF, max_profit = 0\nFor each price: min_price = min(min_price, price), max_profit = max(max_profit, price - min_price)",
            "level_4": "int minPrice = INT_MAX, maxProfit = 0;\nfor(int price : prices) {\n  minPrice = min(minPrice, price);\n  maxProfit = max(maxProfit, price - minPrice);\n}",
            "level_5": "Single pass O(n) greedy. Track minimum price seen and maximum profit achievable by selling at current price.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <climits>\nusing namespace std;\n\nclass Solution {\npublic:\n    int maxProfit(vector<int>& prices) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def maxProfit(self, prices: list[int]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "6\n7 1 5 3 6 4", "expected": "5", "is_hidden": False, "label": "Standard"},
            {"input": "5\n7 6 4 3 1", "expected": "0", "is_hidden": False, "label": "Decreasing prices"},
            {"input": "1\n5", "expected": "0", "is_hidden": True, "label": "Single element", "is_edge_case": True},
            {"input": "2\n1 2", "expected": "1", "is_hidden": True, "label": "Two elements"},
        ],
    },
    {
        "title": "Maximum Subarray",
        "slug": "maximum-subarray",
        "difficulty": "medium",
        "topic_tags": ["arrays", "dynamic_programming"],
        "statement": """Given an integer array `nums`, find the subarray with the largest sum, and return its sum.

**Example:**
```
Input: nums = [-2,1,-3,4,-1,2,1,-5,4]
Output: 6
Explanation: [4,-1,2,1] has the largest sum = 6.
```""",
        "constraints": "1 <= nums.length <= 10^5\n-10^4 <= nums[i] <= 10^4",
        "examples": [{"input": "nums = [-2,1,-3,4,-1,2,1,-5,4]", "output": "6"}],
        "hints_meta": {
            "level_1": "Think: at each position, should you extend the existing subarray or start fresh?",
            "level_2": "Kadane's algorithm: keep a running sum. If the running sum goes negative, reset it to 0.",
            "level_3": "currentSum = 0, maxSum = -INF\nFor each num: currentSum = max(num, currentSum + num), maxSum = max(maxSum, currentSum)",
            "level_4": "int cur = nums[0], best = nums[0];\nfor(int i = 1; i < n; i++) { cur = max(nums[i], cur + nums[i]); best = max(best, cur); }",
            "level_5": "Kadane's Algorithm. O(n) time, O(1) space. Key insight: if current sum drops below 0, it can only hurt future subarrays.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int maxSubArray(vector<int>& nums) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def maxSubArray(self, nums: list[int]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "9\n-2 1 -3 4 -1 2 1 -5 4", "expected": "6", "is_hidden": False, "label": "Standard"},
            {"input": "1\n1", "expected": "1", "is_hidden": False, "label": "Single positive"},
            {"input": "1\n-1", "expected": "-1", "is_hidden": True, "label": "Single negative", "is_edge_case": True},
            {"input": "5\n-1 -2 -3 -4 -5", "expected": "-1", "is_hidden": True, "label": "All negative", "is_edge_case": True},
        ],
    },
    # ── Two Pointers ───────────────────────────────────────────────
    {
        "title": "Valid Palindrome",
        "slug": "valid-palindrome",
        "difficulty": "easy",
        "topic_tags": ["two_pointers", "strings"],
        "statement": """A phrase is a palindrome if, after converting all uppercase letters into lowercase letters and removing all non-alphanumeric characters, it reads the same forward and backward.

Given a string `s`, return `true` if it is a palindrome, or `false` otherwise.

**Example:**
```
Input: s = "A man, a plan, a canal: Panama"
Output: true
```""",
        "constraints": "1 <= s.length <= 2 * 10^5\ns consists only of printable ASCII characters.",
        "examples": [{"input": 's = "A man, a plan, a canal: Panama"', "output": "true"}],
        "hints_meta": {
            "level_1": "Use two pointers, one at each end. Move them toward the center, skipping non-alphanumeric characters.",
            "level_2": "Left pointer moves right while non-alphanumeric. Right pointer moves left while non-alphanumeric. Compare characters after converting to lowercase.",
            "level_3": "left=0, right=n-1\nWhile left < right:\n  skip non-alnum on both sides\n  if tolower(s[left]) != tolower(s[right]): return false\n  left++, right--\nReturn true",
            "level_4": "int l=0, r=s.size()-1;\nwhile(l<r) {\n  while(l<r && !isalnum(s[l])) l++;\n  while(l<r && !isalnum(s[r])) r--;\n  if(tolower(s[l])!=tolower(s[r])) return false;\n  l++; r--;\n}",
            "level_5": "Two pointer O(n) solution. Skip non-alphanumeric chars on both sides and compare.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <string>\nusing namespace std;\n\nclass Solution {\npublic:\n    bool isPalindrome(string s) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def isPalindrome(self, s: str) -> bool:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '"A man, a plan, a canal: Panama"', "expected": "true", "is_hidden": False, "label": "Classic"},
            {"input": '"race a car"', "expected": "false", "is_hidden": False, "label": "Not palindrome"},
            {"input": '" "', "expected": "true", "is_hidden": True, "label": "Space only", "is_edge_case": True},
            {"input": '"a"', "expected": "true", "is_hidden": True, "label": "Single char", "is_edge_case": True},
        ],
    },
    {
        "title": "Container With Most Water",
        "slug": "container-with-most-water",
        "difficulty": "medium",
        "topic_tags": ["two_pointers", "arrays"],
        "statement": """You are given an integer array `height` of length `n`. There are `n` vertical lines drawn such that the two endpoints of the `i`th line are `(i, 0)` and `(i, height[i])`.

Find two lines that together with the x-axis form a container, such that the container contains the most water.

Return the maximum amount of water a container can store.

**Example:**
```
Input: height = [1,8,6,2,5,4,8,3,7]
Output: 49
```""",
        "constraints": "n == height.length\n2 <= n <= 10^5\n0 <= height[i] <= 10^4",
        "examples": [{"input": "height = [1,8,6,2,5,4,8,3,7]", "output": "49"}],
        "hints_meta": {
            "level_1": "Area = min(height[l], height[r]) * (r - l). How do you maximize this?",
            "level_2": "Use two pointers from both ends. Move the pointer pointing to the shorter line inward — why?",
            "level_3": "l=0, r=n-1, maxWater=0\nWhile l<r:\n  water = min(h[l],h[r]) * (r-l)\n  maxWater = max(maxWater, water)\n  if h[l] < h[r]: l++ else r--",
            "level_4": "int l=0, r=h.size()-1, res=0;\nwhile(l<r){ res=max(res, min(h[l],h[r])*(r-l)); if(h[l]<h[r]) l++; else r--; }",
            "level_5": "Greedy two-pointer. Moving the shorter side can only increase area. O(n) time, O(1) space.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int maxArea(vector<int>& height) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def maxArea(self, height: list[int]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "9\n1 8 6 2 5 4 8 3 7", "expected": "49", "is_hidden": False, "label": "Standard"},
            {"input": "2\n1 1", "expected": "1", "is_hidden": False, "label": "Two lines"},
            {"input": "4\n4 3 2 1", "expected": "4", "is_hidden": True, "label": "Decreasing"},
        ],
    },
    # ── Binary Search ──────────────────────────────────────────────
    {
        "title": "Binary Search",
        "slug": "binary-search",
        "difficulty": "easy",
        "topic_tags": ["binary_search"],
        "statement": """Given an array of integers `nums` which is sorted in ascending order, and an integer `target`, write a function to search `target` in `nums`. If `target` exists, then return its index. Otherwise, return `-1`.

You must write an algorithm with `O(log n)` runtime complexity.

**Example:**
```
Input: nums = [-1,0,3,5,9,12], target = 9
Output: 4
```""",
        "constraints": "1 <= nums.length <= 10^4\n-10^4 <= nums[i], target <= 10^4\nAll integers in nums are unique.\nnums is sorted in ascending order.",
        "examples": [{"input": "nums = [-1,0,3,5,9,12], target = 9", "output": "4"}],
        "hints_meta": {
            "level_1": "The array is sorted. Think about how you can eliminate half the search space with each comparison.",
            "level_2": "Maintain low and high pointers. Compute mid and compare nums[mid] with target.",
            "level_3": "low=0, high=n-1\nWhile low<=high:\n  mid=(low+high)/2\n  if nums[mid]==target: return mid\n  elif nums[mid]<target: low=mid+1\n  else: high=mid-1\nReturn -1",
            "level_4": "int lo=0,hi=n-1;\nwhile(lo<=hi){int mid=lo+(hi-lo)/2;\nif(nums[mid]==t) return mid;\nelse if(nums[mid]<t) lo=mid+1;\nelse hi=mid-1;}\nreturn -1;",
            "level_5": "Classic binary search. Note: use lo+(hi-lo)/2 to avoid integer overflow. O(log n) time.",
        },
        "expected_time_complexity": "O(log n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int search(vector<int>& nums, int target) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def search(self, nums: list[int], target: int) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "6\n-1 0 3 5 9 12\n9", "expected": "4", "is_hidden": False, "label": "Found"},
            {"input": "6\n-1 0 3 5 9 12\n2", "expected": "-1", "is_hidden": False, "label": "Not found"},
            {"input": "1\n5\n5", "expected": "0", "is_hidden": True, "label": "Single element found", "is_edge_case": True},
            {"input": "1\n5\n3", "expected": "-1", "is_hidden": True, "label": "Single element not found", "is_edge_case": True},
        ],
    },
    {
        "title": "Find Minimum in Rotated Sorted Array",
        "slug": "find-minimum-rotated-sorted-array",
        "difficulty": "medium",
        "topic_tags": ["binary_search", "arrays"],
        "statement": """Suppose an array of length `n` sorted in ascending order is rotated between `1` and `n` times.

Given the sorted rotated array `nums` of unique elements, return the minimum element of this array.

You must write an algorithm that runs in `O(log n)` time.

**Example:**
```
Input: nums = [3,4,5,1,2]
Output: 1
```""",
        "constraints": "n == nums.length\n1 <= n <= 5000\n-5000 <= nums[i] <= 5000\nAll the integers of nums are unique.\nnums is sorted and rotated between 1 and n times.",
        "examples": [{"input": "nums = [3,4,5,1,2]", "output": "1"}, {"input": "nums = [4,5,6,7,0,1,2]", "output": "0"}],
        "hints_meta": {
            "level_1": "The array has two sorted halves. How can you tell which half contains the minimum?",
            "level_2": "If nums[mid] > nums[right], the minimum is in the right half. Otherwise, it's in the left half (including mid).",
            "level_3": "low=0, high=n-1\nWhile low<high:\n  mid=(low+high)/2\n  if nums[mid]>nums[high]: low=mid+1\n  else: high=mid\nReturn nums[low]",
            "level_4": "int lo=0, hi=n-1;\nwhile(lo<hi){\n  int mid=lo+(hi-lo)/2;\n  if(nums[mid]>nums[hi]) lo=mid+1;\n  else hi=mid;\n}\nreturn nums[lo];",
            "level_5": "Modified binary search. The inflection point (rotation point) is where the minimum lives. O(log n).",
        },
        "expected_time_complexity": "O(log n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int findMin(vector<int>& nums) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def findMin(self, nums: list[int]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "5\n3 4 5 1 2", "expected": "1", "is_hidden": False, "label": "Standard"},
            {"input": "7\n4 5 6 7 0 1 2", "expected": "0", "is_hidden": False, "label": "Larger rotation"},
            {"input": "1\n1", "expected": "1", "is_hidden": True, "label": "Single element", "is_edge_case": True},
            {"input": "3\n3 1 2", "expected": "1", "is_hidden": True, "label": "Small array"},
        ],
    },
    # ── Stack ──────────────────────────────────────────────────────
    {
        "title": "Valid Parentheses",
        "slug": "valid-parentheses",
        "difficulty": "easy",
        "topic_tags": ["stack", "strings"],
        "statement": """Given a string `s` containing just the characters `'('`, `')'`, `'{'`, `'}'`, `'['` and `']'`, determine if the input string is valid.

An input string is valid if:
1. Open brackets must be closed by the same type of brackets.
2. Open brackets must be closed in the correct order.
3. Every close bracket has a corresponding open bracket of the same type.

**Example:**
```
Input: s = "()[]{}"
Output: true
```""",
        "constraints": "1 <= s.length <= 10^4\ns consists of parentheses only '()[]{}'",
        "examples": [{"input": 's = "()[]{}"', "output": "true"}, {"input": 's = "(]"', "output": "false"}],
        "hints_meta": {
            "level_1": "Think about LIFO (Last In, First Out). Which data structure follows this principle?",
            "level_2": "Use a stack. Push opening brackets. When you see a closing bracket, check if the top of the stack is the matching opening bracket.",
            "level_3": "stack S\nFor each char:\n  if it's opening: push to S\n  if it's closing:\n    if S is empty or top != matching: return false\n    pop from S\nReturn S.empty()",
            "level_4": "stack<char> st;\nfor(char c: s){\n  if(c=='(' || c=='{' || c=='[') st.push(c);\n  else{\n    if(st.empty()) return false;\n    if(c==')' && st.top()!='(') return false;\n    // similar for } and ]\n    st.pop();\n  }\n}\nreturn st.empty();",
            "level_5": "Stack-based O(n) solution. Push open brackets, pop and match on close brackets.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <string>\n#include <stack>\nusing namespace std;\n\nclass Solution {\npublic:\n    bool isValid(string s) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def isValid(self, s: str) -> bool:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '"()[]{}"', "expected": "true", "is_hidden": False, "label": "All types"},
            {"input": '"(]"', "expected": "false", "is_hidden": False, "label": "Mismatched"},
            {"input": '"("', "expected": "false", "is_hidden": True, "label": "Unclosed", "is_edge_case": True},
            {"input": '""', "expected": "true", "is_hidden": True, "label": "Empty string", "is_edge_case": True},
            {"input": '"){}"', "expected": "false", "is_hidden": True, "label": "Starts with closing"},
        ],
    },
    {
        "title": "Min Stack",
        "slug": "min-stack",
        "difficulty": "medium",
        "topic_tags": ["stack", "design"],
        "statement": """Design a stack that supports push, pop, top, and retrieving the minimum element in constant time.

Implement the `MinStack` class:
- `MinStack()` initializes the stack object.
- `void push(int val)` pushes the element val onto the stack.
- `void pop()` removes the element on the top of the stack.
- `int top()` gets the top element of the stack.
- `int getMin()` retrieves the minimum element in the stack.

You must implement a solution with `O(1)` time complexity for each function.""",
        "constraints": "-2^31 <= val <= 2^31 - 1\nMethods pop, top and getMin operations will always be called on non-empty stacks.\nAt most 3 * 10^4 calls will be made to push, pop, top, and getMin.",
        "examples": [{"input": 'MinStack operations: push(-3),getMin,push(0),push(-2),getMin,pop,top,getMin', "output": "-3,-2,0,-3"}],
        "hints_meta": {
            "level_1": "You need getMin() to be O(1). What if you stored extra information with each element?",
            "level_2": "Maintain a second stack that only stores minimum values. When pushing, also push the current minimum to the min stack.",
            "level_3": "Two stacks: main and minStack\nPush(x): push x to main. push min(x, minStack.top()) to minStack.\nPop: pop both stacks.\nGetMin: return minStack.top()",
            "level_4": "class MinStack {\n  stack<int> st, mn;\npublic:\n  void push(int v){\n    st.push(v);\n    mn.push(mn.empty() ? v : min(v, mn.top()));\n  }\n  void pop(){ st.pop(); mn.pop(); }\n  int top(){ return st.top(); }\n  int getMin(){ return mn.top(); }\n};",
            "level_5": "Auxiliary min-stack. Each element in minStack records the minimum at that stack depth. O(1) all operations, O(n) space.",
        },
        "expected_time_complexity": "O(1) per operation",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <stack>\n#include <climits>\nusing namespace std;\n\nclass MinStack {\npublic:\n    MinStack() {\n        // Initialize\n    }\n    void push(int val) {\n    }\n    void pop() {\n    }\n    int top() {\n    }\n    int getMin() {\n    }\n};',
            "python": "class MinStack:\n    def __init__(self):\n        pass\n    def push(self, val: int) -> None:\n        pass\n    def pop(self) -> None:\n        pass\n    def top(self) -> int:\n        pass\n    def getMin(self) -> int:\n        pass",
        },
        "test_cases": [
            {"input": "push -3\npush 0\npush -2\ngetMin\npop\ntop\ngetMin", "expected": "-2\n0\n-3", "is_hidden": False, "label": "Standard"},
        ],
    },
    # ── Sliding Window ─────────────────────────────────────────────
    {
        "title": "Longest Substring Without Repeating Characters",
        "slug": "longest-substring-without-repeating-characters",
        "difficulty": "medium",
        "topic_tags": ["sliding_window", "hashing", "strings"],
        "statement": """Given a string `s`, find the length of the longest substring without repeating characters.

**Example:**
```
Input: s = "abcabcbb"
Output: 3
Explanation: "abc" is the answer.
```""",
        "constraints": "0 <= s.length <= 5 * 10^4\ns consists of English letters, digits, symbols and spaces.",
        "examples": [{"input": 's = "abcabcbb"', "output": "3"}, {"input": 's = "bbbbb"', "output": "1"}],
        "hints_meta": {
            "level_1": "Think of a window that slides through the string. What should happen when you encounter a repeated character?",
            "level_2": "Use a sliding window with a set or map. Expand the right boundary, and when a duplicate is found, shrink the left boundary.",
            "level_3": "left=0, map={}, maxLen=0\nFor right in range(n):\n  while s[right] in window: remove s[left], left++\n  add s[right] to window\n  maxLen = max(maxLen, right-left+1)",
            "level_4": "unordered_map<char,int> last;\nint l=0, res=0;\nfor(int r=0;r<n;r++){\n  if(last.count(s[r])) l=max(l,last[s[r]]+1);\n  last[s[r]]=r;\n  res=max(res,r-l+1);\n}",
            "level_5": "Sliding window + hash map storing last seen index. O(n) time. Skip left pointer directly to last occurrence + 1.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(min(m,n)) where m is charset size",
        "starter_code": {
            "cpp": '#include <string>\n#include <unordered_map>\nusing namespace std;\n\nclass Solution {\npublic:\n    int lengthOfLongestSubstring(string s) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def lengthOfLongestSubstring(self, s: str) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '"abcabcbb"', "expected": "3", "is_hidden": False, "label": "Standard"},
            {"input": '"bbbbb"', "expected": "1", "is_hidden": False, "label": "All same"},
            {"input": '""', "expected": "0", "is_hidden": True, "label": "Empty string", "is_edge_case": True},
            {"input": '"au"', "expected": "2", "is_hidden": True, "label": "Two chars"},
        ],
    },
    # ── Linked List ────────────────────────────────────────────────
    {
        "title": "Reverse Linked List",
        "slug": "reverse-linked-list",
        "difficulty": "easy",
        "topic_tags": ["linked_list"],
        "statement": """Given the head of a singly linked list, reverse the list, and return the reversed list.

**Example:**
```
Input: head = [1,2,3,4,5]
Output: [5,4,3,2,1]
```""",
        "constraints": "The number of nodes in the list is the range [0, 5000].\n-5000 <= Node.val <= 5000",
        "examples": [{"input": "head = [1,2,3,4,5]", "output": "[5,4,3,2,1]"}],
        "hints_meta": {
            "level_1": "You need to reverse every pointer. How can you change where each node points without losing the rest of the list?",
            "level_2": "Use three pointers: prev, curr, next. For each node, save next, point curr to prev, then advance.",
            "level_3": "prev=NULL, curr=head\nWhile curr:\n  next = curr->next\n  curr->next = prev\n  prev = curr\n  curr = next\nReturn prev",
            "level_4": "ListNode *prev=nullptr, *curr=head;\nwhile(curr){\n  ListNode* nxt=curr->next;\n  curr->next=prev;\n  prev=curr;\n  curr=nxt;\n}\nreturn prev;",
            "level_5": "Iterative O(n) O(1). Or recursive O(n) O(n) stack space. Iterative preferred for interviews.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": 'struct ListNode {\n    int val;\n    ListNode *next;\n    ListNode() : val(0), next(nullptr) {}\n    ListNode(int x) : val(x), next(nullptr) {}\n    ListNode(int x, ListNode *next) : val(x), next(next) {}\n};\n\nclass Solution {\npublic:\n    ListNode* reverseList(ListNode* head) {\n        // Your code here\n    }\n};',
            "python": "class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n\nclass Solution:\n    def reverseList(self, head: ListNode) -> ListNode:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "5\n1 2 3 4 5", "expected": "5 4 3 2 1", "is_hidden": False, "label": "Standard"},
            {"input": "2\n1 2", "expected": "2 1", "is_hidden": False, "label": "Two nodes"},
            {"input": "0\n", "expected": "", "is_hidden": True, "label": "Empty list", "is_edge_case": True},
            {"input": "1\n1", "expected": "1", "is_hidden": True, "label": "Single node", "is_edge_case": True},
        ],
    },
    # ── Trees ──────────────────────────────────────────────────────
    {
        "title": "Maximum Depth of Binary Tree",
        "slug": "maximum-depth-binary-tree",
        "difficulty": "easy",
        "topic_tags": ["trees", "dfs", "bfs"],
        "statement": """Given the root of a binary tree, return its maximum depth.

A binary tree's maximum depth is the number of nodes along the longest path from the root node down to the farthest leaf node.

**Example:**
```
Input: root = [3,9,20,null,null,15,7]
Output: 3
```""",
        "constraints": "The number of nodes in the tree is in the range [0, 10^4].\n-100 <= Node.val <= 100",
        "examples": [{"input": "root = [3,9,20,null,null,15,7]", "output": "3"}],
        "hints_meta": {
            "level_1": "The depth of a tree is 1 + the depth of its deeper subtree. Does this suggest a recursive approach?",
            "level_2": "Use DFS. The max depth is 1 + max(left depth, right depth). Base case: null node has depth 0.",
            "level_3": "maxDepth(root):\n  if root is null: return 0\n  return 1 + max(maxDepth(root.left), maxDepth(root.right))",
            "level_4": "int maxDepth(TreeNode* root){\n  if(!root) return 0;\n  return 1+max(maxDepth(root->left),maxDepth(root->right));\n}",
            "level_5": "Recursive DFS O(n) O(h) where h is height. Alternatively, BFS level by level counting levels.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(h) where h is height",
        "starter_code": {
            "cpp": 'struct TreeNode {\n    int val;\n    TreeNode *left;\n    TreeNode *right;\n    TreeNode() : val(0), left(nullptr), right(nullptr) {}\n    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}\n};\n\nclass Solution {\npublic:\n    int maxDepth(TreeNode* root) {\n        // Your code here\n    }\n};',
            "python": "class TreeNode:\n    def __init__(self, val=0, left=None, right=None):\n        self.val = val\n        self.left = left\n        self.right = right\n\nclass Solution:\n    def maxDepth(self, root: TreeNode) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "7\n3 9 20 -1 -1 15 7", "expected": "3", "is_hidden": False, "label": "Standard tree"},
            {"input": "2\n1 -1 2", "expected": "2", "is_hidden": False, "label": "Right skewed"},
            {"input": "0\n", "expected": "0", "is_hidden": True, "label": "Empty tree", "is_edge_case": True},
            {"input": "1\n1", "expected": "1", "is_hidden": True, "label": "Single node"},
        ],
    },
    {
        "title": "Invert Binary Tree",
        "slug": "invert-binary-tree",
        "difficulty": "easy",
        "topic_tags": ["trees", "dfs"],
        "statement": """Given the root of a binary tree, invert the tree, and return its root.

**Example:**
```
Input: root = [4,2,7,1,3,6,9]
Output: [4,7,2,9,6,3,1]
```""",
        "constraints": "The number of nodes in the tree is in the range [0, 100].\n-100 <= Node.val <= 100",
        "examples": [{"input": "root = [4,2,7,1,3,6,9]", "output": "[4,7,2,9,6,3,1]"}],
        "hints_meta": {
            "level_1": "To invert a tree, what do you need to do at each node?",
            "level_2": "Swap left and right children at every node. Then recursively invert each subtree.",
            "level_3": "invert(root):\n  if root is null: return\n  swap(root.left, root.right)\n  invert(root.left)\n  invert(root.right)\n  return root",
            "level_4": "TreeNode* invert(TreeNode* root){\n  if(!root) return nullptr;\n  swap(root->left, root->right);\n  invert(root->left); invert(root->right);\n  return root;\n}",
            "level_5": "Simple recursive DFS. Swap at each node. O(n) time O(h) space.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(h)",
        "starter_code": {
            "cpp": 'struct TreeNode {\n    int val;\n    TreeNode *left;\n    TreeNode *right;\n    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}\n};\n\nclass Solution {\npublic:\n    TreeNode* invertTree(TreeNode* root) {\n        // Your code here\n    }\n};',
            "python": "class TreeNode:\n    def __init__(self, val=0, left=None, right=None):\n        self.val = val; self.left = left; self.right = right\n\nclass Solution:\n    def invertTree(self, root: TreeNode) -> TreeNode:\n        pass",
        },
        "test_cases": [
            {"input": "7\n4 2 7 1 3 6 9", "expected": "4 7 2 9 6 3 1", "is_hidden": False, "label": "Full tree"},
            {"input": "0\n", "expected": "", "is_hidden": True, "label": "Empty", "is_edge_case": True},
        ],
    },
    # ── Dynamic Programming ────────────────────────────────────────
    {
        "title": "Climbing Stairs",
        "slug": "climbing-stairs",
        "difficulty": "easy",
        "topic_tags": ["dynamic_programming"],
        "statement": """You are climbing a staircase. It takes `n` steps to reach the top.

Each time you can either climb `1` or `2` steps. In how many distinct ways can you climb to the top?

**Example:**
```
Input: n = 3
Output: 3
Explanation: 1+1+1, 1+2, 2+1
```""",
        "constraints": "1 <= n <= 45",
        "examples": [{"input": "n = 2", "output": "2"}, {"input": "n = 3", "output": "3"}],
        "hints_meta": {
            "level_1": "To reach step n, you must have come from step n-1 (1 step) or step n-2 (2 steps). Do you see a pattern?",
            "level_2": "ways(n) = ways(n-1) + ways(n-2). This is the Fibonacci sequence! What are the base cases?",
            "level_3": "dp[0]=1, dp[1]=1\nFor i from 2 to n: dp[i] = dp[i-1] + dp[i-2]\nReturn dp[n]",
            "level_4": "int a=1, b=1;\nfor(int i=2; i<=n; i++){\n  int c = a+b; a=b; b=c;\n}\nreturn b;",
            "level_5": "Fibonacci DP. O(n) time O(1) space using two variables. Classic intro to DP.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": 'class Solution {\npublic:\n    int climbStairs(int n) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def climbStairs(self, n: int) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "2", "expected": "2", "is_hidden": False, "label": "n=2"},
            {"input": "3", "expected": "3", "is_hidden": False, "label": "n=3"},
            {"input": "1", "expected": "1", "is_hidden": True, "label": "n=1", "is_edge_case": True},
            {"input": "45", "expected": "1836311903", "is_hidden": True, "label": "Max n"},
        ],
    },
    {
        "title": "House Robber",
        "slug": "house-robber",
        "difficulty": "medium",
        "topic_tags": ["dynamic_programming", "arrays"],
        "statement": """You are a professional robber planning to rob houses along a street. Each house has a certain amount of money stashed. All houses are arranged in a row.

Adjacent houses have security systems connected, so you cannot rob two adjacent houses.

Given an integer array `nums` representing the amount of money of each house, return the maximum amount of money you can rob tonight without alerting the police.

**Example:**
```
Input: nums = [2,7,9,3,1]
Output: 12
Explanation: Rob house 1 (2) + house 3 (9) + house 5 (1) = 12
```""",
        "constraints": "1 <= nums.length <= 100\n0 <= nums[i] <= 400",
        "examples": [{"input": "nums = [1,2,3,1]", "output": "4"}, {"input": "nums = [2,7,9,3,1]", "output": "12"}],
        "hints_meta": {
            "level_1": "At each house, you have two choices: rob it (and skip previous) or skip it. What's the recurrence?",
            "level_2": "dp[i] = max(dp[i-1], dp[i-2] + nums[i]). You either skip house i or rob it with the best non-adjacent result.",
            "level_3": "dp[0]=nums[0], dp[1]=max(nums[0],nums[1])\nFor i>=2: dp[i]=max(dp[i-1], dp[i-2]+nums[i])\nReturn dp[n-1]",
            "level_4": "int a=0, b=0;\nfor(int x: nums){ int c=max(b, a+x); a=b; b=c; }\nreturn b;",
            "level_5": "DP with rolling variables. O(n) time O(1) space. At each house, choose to rob or skip.",
        },
        "expected_time_complexity": "O(n)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int rob(vector<int>& nums) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def rob(self, nums: list[int]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "4\n1 2 3 1", "expected": "4", "is_hidden": False, "label": "Standard"},
            {"input": "5\n2 7 9 3 1", "expected": "12", "is_hidden": False, "label": "Larger"},
            {"input": "1\n5", "expected": "5", "is_hidden": True, "label": "Single house", "is_edge_case": True},
            {"input": "2\n1 2", "expected": "2", "is_hidden": True, "label": "Two houses"},
        ],
    },
    # ── Graphs ─────────────────────────────────────────────────────
    {
        "title": "Number of Islands",
        "slug": "number-of-islands",
        "difficulty": "medium",
        "topic_tags": ["graphs", "dfs", "bfs"],
        "statement": """Given an `m x n` 2D binary grid `grid` which represents a map of `'1'`s (land) and `'0'`s (water), return the number of islands.

An island is surrounded by water and is formed by connecting adjacent lands horizontally or vertically. You may assume all four edges of the grid are surrounded by water.

**Example:**
```
Input: grid = [
  ["1","1","0","0","0"],
  ["1","1","0","0","0"],
  ["0","0","1","0","0"],
  ["0","0","0","1","1"]
]
Output: 3
```""",
        "constraints": "m == grid.length\nn == grid[i].length\n1 <= m, n <= 300\ngrid[i][j] is '0' or '1'",
        "examples": [{"input": "4x5 grid", "output": "3"}],
        "hints_meta": {
            "level_1": "When you find a '1', how can you mark all connected '1's as visited?",
            "level_2": "Use DFS or BFS. When you encounter an unvisited '1', increment count and flood-fill all connected cells.",
            "level_3": "count=0\nFor each cell (i,j):\n  if grid[i][j]=='1':\n    count++\n    dfs(i,j)  // mark all connected 1s as visited ('0')\nReturn count",
            "level_4": "void dfs(grid,i,j){\n  if(out of bounds or grid[i][j]!='1') return;\n  grid[i][j]='0';\n  dfs(i+1,j);dfs(i-1,j);dfs(i,j+1);dfs(i,j-1);\n}",
            "level_5": "DFS flood-fill. Modify grid in-place to mark visited. O(m*n) time and space.",
        },
        "expected_time_complexity": "O(m*n)",
        "expected_space_complexity": "O(m*n)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int numIslands(vector<vector<char>>& grid) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def numIslands(self, grid: list[list[str]]) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "4 5\n1 1 0 0 0\n1 1 0 0 0\n0 0 1 0 0\n0 0 0 1 1", "expected": "3", "is_hidden": False, "label": "Standard"},
            {"input": "1 1\n1", "expected": "1", "is_hidden": True, "label": "Single land", "is_edge_case": True},
            {"input": "1 1\n0", "expected": "0", "is_hidden": True, "label": "All water", "is_edge_case": True},
        ],
    },
    {
        "title": "Clone Graph",
        "slug": "clone-graph",
        "difficulty": "medium",
        "topic_tags": ["graphs", "dfs", "hashing"],
        "statement": """Given a reference of a node in a connected undirected graph, return a deep copy (clone) of the graph.

Each node in the graph contains a value (int) and a list of its neighbors.

**Example:**
```
Input: adjList = [[2,4],[1,3],[2,4],[1,3]]
Output: [[2,4],[1,3],[2,4],[1,3]]
```""",
        "constraints": "The number of nodes in the graph is in the range [0, 100].\n1 <= Node.val <= 100\nNode.val is unique for each node.",
        "examples": [{"input": "adjList = [[2,4],[1,3],[2,4],[1,3]]", "output": "[[2,4],[1,3],[2,4],[1,3]]"}],
        "hints_meta": {
            "level_1": "You need to avoid visiting the same node twice. How do you track visited nodes?",
            "level_2": "Use a hash map from original node to its clone. During DFS, if a node is already cloned, return the existing clone.",
            "level_3": "visited = {}\nclone(node):\n  if node in visited: return visited[node]\n  copy = new Node(node.val)\n  visited[node] = copy\n  for neighbor in node.neighbors:\n    copy.neighbors.append(clone(neighbor))\n  return copy",
            "level_4": "unordered_map<Node*, Node*> visited;\nNode* clone(Node* node){\n  if(!node) return nullptr;\n  if(visited.count(node)) return visited[node];\n  Node* copy=new Node(node->val);\n  visited[node]=copy;\n  for(auto nb: node->neighbors) copy->neighbors.push_back(clone(nb));\n  return copy;\n}",
            "level_5": "DFS with hash map memoization. The hash map prevents infinite loops and ensures each node is cloned once. O(n+e) time.",
        },
        "expected_time_complexity": "O(n + e)",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <unordered_map>\nusing namespace std;\n\nclass Node {\npublic:\n    int val;\n    vector<Node*> neighbors;\n    Node(int _val) : val(_val) {}\n};\n\nclass Solution {\npublic:\n    Node* cloneGraph(Node* node) {\n        // Your code here\n    }\n};',
            "python": "class Node:\n    def __init__(self, val=0, neighbors=None):\n        self.val = val\n        self.neighbors = neighbors if neighbors else []\n\nclass Solution:\n    def cloneGraph(self, node: Node) -> Node:\n        pass",
        },
        "test_cases": [
            {"input": "0\n", "expected": "", "is_hidden": True, "label": "Empty graph", "is_edge_case": True},
        ],
    },
    # ── Hashing / Design ───────────────────────────────────────────
    {
        "title": "Group Anagrams",
        "slug": "group-anagrams",
        "difficulty": "medium",
        "topic_tags": ["hashing", "strings", "sorting"],
        "statement": """Given an array of strings `strs`, group the anagrams together. You can return the answer in any order.

**Example:**
```
Input: strs = ["eat","tea","tan","ate","nat","bat"]
Output: [["bat"],["nat","tan"],["ate","eat","tea"]]
```""",
        "constraints": "1 <= strs.length <= 10^4\n0 <= strs[i].length <= 100\nstrs[i] consists of lowercase English letters",
        "examples": [{"input": 'strs = ["eat","tea","tan","ate","nat","bat"]', "output": '[["bat"],["nat","tan"],["ate","eat","tea"]]'}],
        "hints_meta": {
            "level_1": "Anagrams have a unique property when you sort their characters. What is it?",
            "level_2": "Sort each string to get its canonical form. Use this sorted form as a hash map key.",
            "level_3": "map<string, vector<string>> groups\nFor each word:\n  sorted_word = sort(word)\n  groups[sorted_word].push_back(word)\nReturn all values",
            "level_4": "unordered_map<string,vector<string>> mp;\nfor(auto& s: strs){\n  string key=s; sort(key.begin(),key.end());\n  mp[key].push_back(s);\n}\nvector<vector<string>> res;\nfor(auto& [k,v]: mp) res.push_back(v);\nreturn res;",
            "level_5": "Hash map with sorted string as key. O(n * k log k) where k is max string length. Alternative: character count array as key for O(n*k).",
        },
        "expected_time_complexity": "O(n * k log k)",
        "expected_space_complexity": "O(n * k)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <string>\n#include <unordered_map>\n#include <algorithm>\nusing namespace std;\n\nclass Solution {\npublic:\n    vector<vector<string>> groupAnagrams(vector<string>& strs) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '6\neat tea tan ate nat bat', "expected": "bat\nnat tan\nate eat tea", "is_hidden": False, "label": "Standard"},
            {"input": '1\n""', "expected": '""', "is_hidden": True, "label": "Single empty string"},
        ],
    },
    {
        "title": "Top K Frequent Elements",
        "slug": "top-k-frequent-elements",
        "difficulty": "medium",
        "topic_tags": ["hashing", "sorting", "heap"],
        "statement": """Given an integer array `nums` and an integer `k`, return the `k` most frequent elements. You may return the answer in any order.

**Example:**
```
Input: nums = [1,1,1,2,2,3], k = 2
Output: [1,2]
```""",
        "constraints": "1 <= nums.length <= 10^5\n-10^4 <= nums[i] <= 10^4\nk is in the range [1, the number of unique elements]\nIt is guaranteed that the answer is unique.",
        "examples": [{"input": "nums = [1,1,1,2,2,3], k = 2", "output": "[1,2]"}],
        "hints_meta": {
            "level_1": "Count frequency of each element first. Then how do you find the top k?",
            "level_2": "Use a hash map for counts, then a min-heap of size k, or bucket sort by frequency.",
            "level_3": "Count frequencies with map.\nSort by frequency descending.\nReturn first k elements.",
            "level_4": "unordered_map<int,int> freq;\nfor(int x: nums) freq[x]++;\nvector<pair<int,int>> v(freq.begin(),freq.end());\nsort(v.begin(),v.end(),[](auto&a,auto&b){return a.second>b.second;});\n// return first k elements",
            "level_5": "Bucket sort approach is O(n). Create frequency array where index = frequency, then scan from high frequency to low.",
        },
        "expected_time_complexity": "O(n log k) with heap",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <unordered_map>\nusing namespace std;\n\nclass Solution {\npublic:\n    vector<int> topKFrequent(vector<int>& nums, int k) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def topKFrequent(self, nums: list[int], k: int) -> list[int]:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "6\n1 1 1 2 2 3\n2", "expected": "1 2", "is_hidden": False, "label": "Standard"},
            {"input": "1\n1\n1", "expected": "1", "is_hidden": True, "label": "Single element", "is_edge_case": True},
        ],
    },
    # ── Additional Problems ────────────────────────────────────────
    {
        "title": "Merge Two Sorted Lists",
        "slug": "merge-two-sorted-lists",
        "difficulty": "easy",
        "topic_tags": ["linked_list", "sorting"],
        "statement": """You are given the heads of two sorted linked lists `list1` and `list2`.

Merge the two lists into one sorted list. Return the head of the merged linked list.

**Example:**
```
Input: list1 = [1,2,4], list2 = [1,3,4]
Output: [1,1,2,3,4,4]
```""",
        "constraints": "The number of nodes in both lists is in the range [0, 50].\n-100 <= Node.val <= 100\nBoth list1 and list2 are sorted in non-decreasing order.",
        "examples": [{"input": "list1 = [1,2,4], list2 = [1,3,4]", "output": "[1,1,2,3,4,4]"}],
        "hints_meta": {
            "level_1": "Compare the heads of both lists. Which one should come first?",
            "level_2": "Use a dummy node to simplify edge cases. Maintain a current pointer and advance the smaller list's head.",
            "level_3": "dummy = new Node(0), cur = dummy\nWhile both non-null:\n  if list1.val <= list2.val: cur.next = list1, list1 = list1.next\n  else: cur.next = list2, list2 = list2.next\n  cur = cur.next\nAttach remaining",
            "level_4": "ListNode* dummy=new ListNode(0), *cur=dummy;\nwhile(l1&&l2){\n  if(l1->val<=l2->val){cur->next=l1;l1=l1->next;}\n  else{cur->next=l2;l2=l2->next;}\n  cur=cur->next;\n}\ncur->next=l1?l1:l2;\nreturn dummy->next;",
            "level_5": "Dummy node pattern eliminates head edge cases. O(n+m) time O(1) space.",
        },
        "expected_time_complexity": "O(n + m)",
        "expected_space_complexity": "O(1)",
        "starter_code": {
            "cpp": 'struct ListNode { int val; ListNode* next; ListNode(int x): val(x), next(nullptr){} };\n\nclass Solution {\npublic:\n    ListNode* mergeTwoLists(ListNode* list1, ListNode* list2) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def mergeTwoLists(self, list1, list2):\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "3\n1 2 4\n3\n1 3 4", "expected": "1 1 2 3 4 4", "is_hidden": False, "label": "Standard"},
            {"input": "0\n\n0\n", "expected": "", "is_hidden": True, "label": "Both empty", "is_edge_case": True},
        ],
    },
    {
        "title": "Coin Change",
        "slug": "coin-change",
        "difficulty": "medium",
        "topic_tags": ["dynamic_programming"],
        "statement": """You are given an integer array `coins` representing coins of different denominations and an integer `amount` representing a total amount of money.

Return the fewest number of coins that you need to make up that amount. If that amount of money cannot be made up by any combination of the coins, return `-1`.

You may assume that you have an infinite number of each kind of coin.

**Example:**
```
Input: coins = [1,5,10,25], amount = 36
Output: 3
Explanation: 25+10+1 = 36 with 3 coins
```""",
        "constraints": "1 <= coins.length <= 12\n1 <= coins[i] <= 2^31 - 1\n0 <= amount <= 10^4",
        "examples": [{"input": "coins = [1,5,10,25], amount = 36", "output": "3"}, {"input": "coins = [2], amount = 3", "output": "-1"}],
        "hints_meta": {
            "level_1": "Think bottom up. What's the minimum coins needed for amount 0? For amount 1? Build up.",
            "level_2": "dp[i] = minimum coins to make amount i. dp[0] = 0. For each amount, try each coin.",
            "level_3": "dp = [INF] * (amount+1), dp[0]=0\nFor i in 1..amount:\n  For each coin:\n    if coin <= i: dp[i] = min(dp[i], dp[i-coin]+1)\nReturn dp[amount] if != INF else -1",
            "level_4": "vector<int> dp(amount+1, INT_MAX);\ndp[0]=0;\nfor(int i=1;i<=amount;i++)\n  for(int c:coins)\n    if(c<=i && dp[i-c]!=INT_MAX)\n      dp[i]=min(dp[i],dp[i-c]+1);\nreturn dp[amount]==INT_MAX?-1:dp[amount];",
            "level_5": "Bottom-up DP. dp[i] = minimum coins for amount i. Classic unbounded knapsack variant. O(amount * coins) time.",
        },
        "expected_time_complexity": "O(amount * n)",
        "expected_space_complexity": "O(amount)",
        "starter_code": {
            "cpp": '#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int coinChange(vector<int>& coins, int amount) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def coinChange(self, coins: list[int], amount: int) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "4\n1 5 10 25\n36", "expected": "3", "is_hidden": False, "label": "Standard"},
            {"input": "1\n2\n3", "expected": "-1", "is_hidden": False, "label": "Impossible"},
            {"input": "1\n1\n0", "expected": "0", "is_hidden": True, "label": "Amount 0", "is_edge_case": True},
        ],
    },
    {
        "title": "Longest Common Subsequence",
        "slug": "longest-common-subsequence",
        "difficulty": "medium",
        "topic_tags": ["dynamic_programming", "strings"],
        "statement": """Given two strings `text1` and `text2`, return the length of their longest common subsequence. If there is no common subsequence, return `0`.

A subsequence is a string generated from the original string with some characters deleted without changing the relative order of the remaining characters.

**Example:**
```
Input: text1 = "abcde", text2 = "ace"
Output: 3
Explanation: LCS is "ace"
```""",
        "constraints": "1 <= text1.length, text2.length <= 1000\ntext1 and text2 consist of only lowercase English characters.",
        "examples": [{"input": 'text1 = "abcde", text2 = "ace"', "output": "3"}],
        "hints_meta": {
            "level_1": "Try thinking of what happens when the last characters match vs. don't match.",
            "level_2": "If text1[i]==text2[j]: dp[i][j] = dp[i-1][j-1] + 1. Else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])",
            "level_3": "dp = 2D array (m+1)x(n+1), all 0\nFor i in 1..m, j in 1..n:\n  if text1[i-1]==text2[j-1]: dp[i][j]=dp[i-1][j-1]+1\n  else: dp[i][j]=max(dp[i-1][j],dp[i][j-1])\nReturn dp[m][n]",
            "level_4": "vector<vector<int>> dp(m+1,vector<int>(n+1,0));\nfor(int i=1;i<=m;i++) for(int j=1;j<=n;j++)\n  dp[i][j]=(t1[i-1]==t2[j-1])? dp[i-1][j-1]+1 : max(dp[i-1][j],dp[i][j-1]);",
            "level_5": "Classic 2D DP. O(m*n) time and space. Can optimize to O(min(m,n)) space.",
        },
        "expected_time_complexity": "O(m * n)",
        "expected_space_complexity": "O(m * n)",
        "starter_code": {
            "cpp": '#include <string>\n#include <vector>\nusing namespace std;\n\nclass Solution {\npublic:\n    int longestCommonSubsequence(string text1, string text2) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def longestCommonSubsequence(self, text1: str, text2: str) -> int:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '"abcde"\n"ace"', "expected": "3", "is_hidden": False, "label": "Standard"},
            {"input": '"abc"\n"abc"', "expected": "3", "is_hidden": False, "label": "Identical"},
            {"input": '"abc"\n"def"', "expected": "0", "is_hidden": True, "label": "No common chars"},
        ],
    },
    {
        "title": "Word Search",
        "slug": "word-search",
        "difficulty": "medium",
        "topic_tags": ["graphs", "dfs", "backtracking"],
        "statement": """Given an `m x n` grid of characters `board` and a string `word`, return `true` if `word` exists in the grid.

The word can be constructed from letters of sequentially adjacent cells, where adjacent cells are horizontally or vertically neighboring. The same letter cell may not be used more than once.

**Example:**
```
Input: board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "ABCCED"
Output: true
```""",
        "constraints": "m == board.length\nn = board[i].length\n1 <= m, n <= 6\n1 <= word.length <= 15\nboard and word consists of only lowercase and uppercase English letters.",
        "examples": [{"input": 'board (3x4), word = "ABCCED"', "output": "true"}],
        "hints_meta": {
            "level_1": "Try starting DFS from each cell that matches the first character of the word.",
            "level_2": "Use DFS with backtracking. Mark cells as visited before recursing, unmark after.",
            "level_3": "For each cell matching word[0]:\n  dfs(r,c,index=0):\n    if index==len(word): return true\n    if out of bounds or visited or board[r][c]!=word[index]: return false\n    mark visited, recurse 4 directions, unmark",
            "level_4": "void dfs(board,r,c,word,idx,found){\n  if(idx==word.size()){found=true;return;}\n  if(r<0||r>=m||c<0||c>=n||visited[r][c]||board[r][c]!=word[idx]) return;\n  visited[r][c]=true;\n  dfs(r+1,c,...); dfs(r-1,c,...); ...\n  visited[r][c]=false;\n}",
            "level_5": "DFS + backtracking. Mark cells to avoid reuse. Unmark on backtrack. O(m*n*4^L) time where L is word length.",
        },
        "expected_time_complexity": "O(m * n * 4^L)",
        "expected_space_complexity": "O(L) for recursion stack",
        "starter_code": {
            "cpp": '#include <vector>\n#include <string>\nusing namespace std;\n\nclass Solution {\npublic:\n    bool exist(vector<vector<char>>& board, string word) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def exist(self, board: list[list[str]], word: str) -> bool:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": '3 4\nA B C E\nS F C S\nA D E E\n"ABCCED"', "expected": "true", "is_hidden": False, "label": "Found"},
            {"input": '3 4\nA B C E\nS F C S\nA D E E\n"ABCB"', "expected": "false", "is_hidden": False, "label": "Reuse needed"},
        ],
    },
    {
        "title": "Merge Intervals",
        "slug": "merge-intervals",
        "difficulty": "medium",
        "topic_tags": ["arrays", "sorting"],
        "statement": """Given an array of `intervals` where `intervals[i] = [starti, endi]`, merge all overlapping intervals, and return an array of the non-overlapping intervals that cover all the intervals in the input.

**Example:**
```
Input: intervals = [[1,3],[2,6],[8,10],[15,18]]
Output: [[1,6],[8,10],[15,18]]
```""",
        "constraints": "1 <= intervals.length <= 10^4\nintervals[i].length == 2\n0 <= starti <= endi <= 10^4",
        "examples": [{"input": "intervals = [[1,3],[2,6],[8,10],[15,18]]", "output": "[[1,6],[8,10],[15,18]]"}],
        "hints_meta": {
            "level_1": "If you sort intervals by start time, which intervals can possibly overlap?",
            "level_2": "After sorting, two adjacent intervals overlap if intervals[i].start <= intervals[i-1].end. Merge by extending the end.",
            "level_3": "Sort by start\nresult = [intervals[0]]\nFor each interval:\n  if interval.start <= result.back().end:\n    result.back().end = max(result.back().end, interval.end)\n  else: result.push_back(interval)",
            "level_4": "sort(iv.begin(),iv.end());\nvector<vector<int>> res={iv[0]};\nfor(auto& cur:iv){\n  if(cur[0]<=res.back()[1]) res.back()[1]=max(res.back()[1],cur[1]);\n  else res.push_back(cur);\n}",
            "level_5": "Sort + linear scan. O(n log n) due to sorting. The key insight is that after sorting, only adjacent intervals can overlap.",
        },
        "expected_time_complexity": "O(n log n)",
        "expected_space_complexity": "O(n)",
        "starter_code": {
            "cpp": '#include <vector>\n#include <algorithm>\nusing namespace std;\n\nclass Solution {\npublic:\n    vector<vector<int>> merge(vector<vector<int>>& intervals) {\n        // Your code here\n    }\n};',
            "python": "class Solution:\n    def merge(self, intervals: list[list[int]]) -> list[list[int]]:\n        # Your code here\n        pass",
        },
        "test_cases": [
            {"input": "4\n1 3\n2 6\n8 10\n15 18", "expected": "1 6\n8 10\n15 18", "is_hidden": False, "label": "Standard"},
            {"input": "2\n1 4\n4 5", "expected": "1 5", "is_hidden": False, "label": "Touch at boundary"},
            {"input": "1\n1 4", "expected": "1 4", "is_hidden": True, "label": "Single interval", "is_edge_case": True},
        ],
    },
]


async def seed():
    import app.models  # noqa: F401 — ensure all models are registered

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if already seeded
        from sqlalchemy import select
        from app.models.problem import Problem
        result = await db.execute(select(Problem).limit(1))
        if result.scalar_one_or_none():
            print("✅ Database already seeded. Skipping.")
            return

        print("🌱 Seeding database...")

        # Create demo user
        from app.models.user import User
        demo_user = User(
            email="demo@algoflow.dev",
            username="demo",
            hashed_password=hash_password("demo1234"),
            full_name="Demo User",
            is_verified=True,
        )
        db.add(demo_user)

        # Create problems (copy dicts so seed() is safe to call repeatedly)
        from app.models.problem import Problem, TestCase
        for raw_prob in PROBLEMS:
            prob_data = dict(raw_prob)
            test_cases_data = prob_data.pop("test_cases", [])
            problem = Problem(**prob_data)
            db.add(problem)
            await db.flush()

            for i, tc in enumerate(test_cases_data):
                test_case = TestCase(
                    problem_id=problem.id,
                    input_data=tc["input"],
                    expected_output=tc["expected"],
                    is_hidden=tc.get("is_hidden", False),
                    is_edge_case=tc.get("is_edge_case", False),
                    label=tc.get("label"),
                    order_index=i,
                )
                db.add(test_case)

        await db.commit()
        print(f"✅ Seeded {len(PROBLEMS)} problems successfully!")
        print("📧 Demo account: demo@algoflow.dev / demo1234")


if __name__ == "__main__":
    asyncio.run(seed())
