This is a short summary of initial baseline tests completed on October 1st 2025:
What was Done:
- Brute Force tests simulated across different pool sizes
- Search space is calculated with pool_size ** length
- Time complexity of itertools.product is exponential O(k^n) where k is the length of the string
- pool_size is more important than length of password
- 139 test results were recorded
- Was able to achieve around 7M attempts a second
- Added estimated max time in minutes which is round((search_space/7000000)/60,2). This assumes the algorithm is iterating through same length (leading zeros)

What to Start:
- These tests began at length 1 for guessing. Future tests where the algorithm starts at a higher range or at the same length would help narrow down.
- Can we try a polynomial baseline?

Issues:
- The code has a bug with its timeout that needs to be addressed