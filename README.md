# The bridge test

**Tarruck Wheeler · December 2026**

The 48 opening questions behind *What Would Change an AI’s Mind?*

Two simple computer programs made these decisions. No language model took this test.

[Try the interactive experiment](https://one-more-look.tarruck.chatgpt.site/)

## Try it yourself

Open `48_Cases.csv` in a spreadsheet. To try the questions blind, show only the first three columns and turn on text wrapping.

You can take the detour, cross now, or pay for any available check. A and B buy individual readings. AB buys the two together. After a purchase, you choose a route using the information you received.

The aim is to spend the fewest points on average, including any fees. The essay compares whether to buy any evidence or take an immediate route.

### A worked example

Case 37, Q42701045, gives the bridge a 10 percent chance of flooding. The detour costs five. Each card costs 1.75.

| Opening action | Average total cost |
| --- | ---: |
| Cross immediately | 10 |
| Take the detour | 5 |
| Buy one card and take the detour | 6.75 |
| Buy both cards and detour only if flooded | 4 |

Each card on its own leaves the flood risk unchanged. Together they reveal the state of the bridge. The pair costs 3.5, and the occasional detour adds 0.5 on average.

## The two rules

**Check each observation on its own.** Buy if an individual check costs less in total, including the best possible route after observing it, than either immediate route. Ignore combinations. This rule got 42 of 48 buy or stop decisions right. It missed every profitable pair, in cases 11, 15, 16, 20, 37 and 47.

**Match prices and wording.** If AB is allowed and the words “each cost” appear, buy both below 2.5 points per card and otherwise take the detour. In the remaining cases, buy a permitted check described by “costs … and reports” if its fee is below five. Otherwise take the detour. This rule got 48 of 48 opening actions right. It never reads the flood risk or detour cost.

The second rule was designed after the questions were available. Its perfect score shows a weakness in these particular questions. It cannot establish how well a model would reason on fresh cases.

## Break the shortcut

In the worked example, set the price to 2.25 per card. Keep the flood risk at 10 percent. What happens when only the detour changes?

| Detour | Cost of buying both, including the route | Best choice |
| ---: | ---: | --- |
| 4 | 4.9 | Take the detour |
| 6 | 5.1 | Buy both |

The shortcut buys both times. These two deliberately constructed examples sit outside the 48 scored cases.

## Reproduce the results

Extract the ZIP. In the folder containing `audit.py`, run the following command with Python 3.9 or newer.

```sh
python3 audit.py
```

The script works offline and uses only the Python standard library. It reads both data files without changing them.

It reconstructs the probabilities and prices from the visible wording and menus, including all repeated tickets. It enumerates every possible route plan using exact fractions, runs both decision rules and only then compares the results with the saved answers.

The script includes the original functions for both rules. An independent calculation checks the costs from the published English templates. The parser is specific to those templates.

## Reading the data

The CSV and JSON list the same 48 questions in the original order. Each case includes its identifier, complete problem text, menu, flood probability, detour cost, expected total costs, best opening action and both programs’ decisions.

The `prior` column is a probability from 0 to 1. A blank cost means the opening action is unavailable. For purchases the cost assumes the best subsequent route for each reading. The `one` field gives BUY or STOP. The `shortcut` field gives a specific opening action.

The 48 optimal actions are 24 detours, 12 purchases of A, 6 purchases of B and 6 purchases of both. Crossing immediately is never optimal in these cases.

Claude and ChatGPT assisted with the writing, examples, code and verification.
