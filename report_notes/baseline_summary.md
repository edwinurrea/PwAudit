## PWAudit Baseline
### Our Baselines
We chose two well known baseline algorithms in our project: brute force and dictionary attack. Brute force will attempt every iteration of characters - allowing duplicatation - across a given length until the password is cracked. The dictionary attack follows a pattern set such as years and words which tightens down the pool size to crack.

Our Python code utilizes a well known iteration tool for solving problems like this called the itertools.product and itertools.chain methods. The brute force algorithm utilizes the itertools.product which is provided an input of characters and will then permeate throughout the character set until the password is cracked. The Dictionary Attack algorithm utilizes the itertools.chain method which is given multiple character sets of a specific type and then building them into a pattern.

#### Why Brute Force?
When solving a problem using an algorithm, the first approach is to choose a brute force algorithm that solves it head on without attention towards time or space efficiency. When evaluating the GNPassGAN algorithm, we started with the brute force and dictionary algorithm approaches to cracking a password to illustrate how the efficiencies of algorithms have drastically improved from initial designs.

## Time Complexity
### Brute Force is Exponential
The brute force algorithm contains exponential growth which is notated as O(k^n) where k is the character set count and n is the length of the password it is cracking.

This is because of a few critical components:

1. Duplicates are allow - If duplicates were not allowed, the algorithm would have to compensate for the change in the character set it can choose in throughout the iterations causing it to be factorial or notated as O(n!).
2. Attack is using product - the basic operation that is occurring within the itertools.product is multiplicative because it generates the Cartesian product of the character set that it is provided. As n increases, the difference becomes dramatic. The dictionary attack mentioned below follows the linear approach.

This algorithm is not efficient because memory can exploded quickly - which was the driving limitation of the algorithm. Performance of the algorithm deteriorated rapidly the higher the length and/or the character set got.

Best case scenario (when first attempt): O(1)
Worst case scenario: O(SUM(c^t) where t is from min to max
Average Case (randomly in search space): O(k^n)

### Dictionary with Pattern Set is Linear
The dictionary attack algorithm that was utilized in the baseline following the itertools.chain method is linear and is notated as O(n). This approach is more efficient than brute force because it essentially flattens the character set. In our code we build a variable called sequences_to_test which is generated based on the pattern provided in the configuration. The algorithm then iterates through the premade list without having to create the possible combinations from scratch like the brute force algorithm.

Best case scenario: O(1)
Worst case scenario: O(n)
Average Case: O(n)