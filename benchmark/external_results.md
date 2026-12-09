# External benchmark results — LongMemEval (third-party authored)

Protocol: `benchmark/EXTERNAL.md` (committed before this run).
Data file SHA-256 verified: `08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894`

Dataset: **LongMemEval** (`longmemeval_s`, Wu et al., ICLR 2025),
used as-is; subset = every 10th instance by file order, N = 50.
Metric: deterministic **answer-evidence recall** — the gold answer
string appears in the context the condition hands to a model.
Not the official LLM-judge accuracy; not comparable to published
LongMemEval scores. Context tokens: ceil(chars/4), as everywhere
in this repo.

## Totals

| condition | answer found | total context tokens | avg tokens / question |
|---|---|---|---|
| flat (BM25 top-5 turns) | 27/50 | 63088 | 1261.8 |
| graph-window (seeds + NEXT +/-2) | 27/50 | 236056 | 4721.1 |
| graph-session (seeds + whole session) | 28/50 | 506419 | 10128.4 |

## By question type

| type | n | flat | graph-window | graph-session |
|---|---|---|---|---|
| single-session-user | 7 | 6 | 6 | 6 |
| multi-session | 14 | 9 | 9 | 10 |
| single-session-preference | 3 | 0 | 0 | 0 |
| temporal-reasoning | 13 | 3 | 3 | 3 |
| knowledge-update | 8 | 6 | 6 | 6 |
| single-session-assistant | 5 | 3 | 3 | 3 |

## Per instance

| id | type | flat | graph-window | graph-session | flat tok | win tok | ses tok |
|---|---|---|---|---|---|---|---|
| e47becba | single-session-user | OK | OK | OK | 1286 | 5052 | 14798 |
| 5d3d2817 | single-session-user | OK | OK | OK | 1089 | 6034 | 9753 |
| c8c3f81d | single-session-user | OK | OK | OK | 2188 | 4556 | 6020 |
| b86304ba | single-session-user | MISS | MISS | MISS | 1460 | 5785 | 16119 |
| 15745da0 | single-session-user | OK | OK | OK | 1723 | 4896 | 9176 |
| 76d63226 | single-session-user | OK | OK | OK | 1006 | 3638 | 5497 |
| c14c00dd | single-session-user | OK | OK | OK | 1463 | 6317 | 12961 |
| 0a995998 | multi-session | OK | OK | OK | 1783 | 6090 | 13913 |
| c4a1ceb8 | multi-session | OK | OK | OK | 1832 | 6043 | 14811 |
| 80ec1f4f | multi-session | OK | OK | OK | 1554 | 4741 | 8805 |
| 00ca467f | multi-session | OK | OK | OK | 1984 | 7371 | 14161 |
| a9f6b44c | multi-session | OK | OK | OK | 1398 | 3740 | 8747 |
| 1a8a66a6 | multi-session | OK | OK | OK | 568 | 4977 | 15823 |
| edced276_abs | multi-session | MISS | MISS | MISS | 1469 | 6966 | 13832 |
| caf03d32 | single-session-preference | MISS | MISS | MISS | 263 | 5718 | 13482 |
| 505af2f5 | single-session-preference | MISS | MISS | MISS | 681 | 5925 | 9485 |
| 1c0ddc50 | single-session-preference | MISS | MISS | MISS | 371 | 5517 | 12126 |
| e6041065 | multi-session | MISS | MISS | MISS | 524 | 4970 | 13418 |
| e25c3b8d | multi-session | MISS | MISS | MISS | 1506 | 2418 | 2908 |
| 720133ac | multi-session | MISS | MISS | OK | 1241 | 5001 | 9590 |
| 0ea62687 | multi-session | OK | OK | OK | 1140 | 4939 | 11805 |
| 09ba9854 | multi-session | OK | OK | OK | 1110 | 4762 | 5489 |
| a346bb18 | multi-session | OK | OK | OK | 1679 | 5727 | 14843 |
| a96c20ee_abs | multi-session | MISS | MISS | MISS | 1816 | 5338 | 11216 |
| gpt4_4929293a | temporal-reasoning | OK | OK | OK | 927 | 3919 | 7821 |
| gpt4_18c2b244 | temporal-reasoning | MISS | MISS | MISS | 1771 | 4673 | 9847 |
| gpt4_45189cb4 | temporal-reasoning | MISS | MISS | MISS | 2833 | 4932 | 8341 |
| gpt4_8e165409 | temporal-reasoning | MISS | MISS | MISS | 1884 | 3744 | 7075 |
| gpt4_85da3956 | temporal-reasoning | MISS | MISS | MISS | 1361 | 2090 | 2656 |
| gpt4_d6585ce9 | temporal-reasoning | MISS | MISS | MISS | 1632 | 6255 | 16345 |
| 4dfccbf8 | temporal-reasoning | MISS | MISS | MISS | 1048 | 4491 | 17147 |
| 0bb5a684 | temporal-reasoning | MISS | MISS | MISS | 1073 | 4549 | 4549 |
| gpt4_70e84552 | temporal-reasoning | MISS | MISS | MISS | 1555 | 5295 | 12165 |
| e4e14d04 | temporal-reasoning | MISS | MISS | MISS | 499 | 5563 | 7438 |
| d01c6aa8 | temporal-reasoning | OK | OK | OK | 864 | 5134 | 9422 |
| 6613b389 | temporal-reasoning | OK | OK | OK | 1007 | 5660 | 11600 |
| gpt4_70e84552_abs | temporal-reasoning | MISS | MISS | MISS | 1438 | 2917 | 9554 |
| 945e3d21 | knowledge-update | OK | OK | OK | 535 | 5810 | 11543 |
| 4d6b87c8 | knowledge-update | OK | OK | OK | 629 | 4416 | 6987 |
| e493bb7c | knowledge-update | OK | OK | OK | 1173 | 4764 | 7796 |
| e61a7584 | knowledge-update | OK | OK | OK | 1317 | 4193 | 6758 |
| 59524333 | knowledge-update | OK | OK | OK | 955 | 3702 | 6033 |
| 69fee5aa | knowledge-update | MISS | MISS | MISS | 1465 | 5016 | 10965 |
| ba61f0b9 | knowledge-update | OK | OK | OK | 1403 | 4495 | 8256 |
| 0ddfec37_abs | knowledge-update | MISS | MISS | MISS | 773 | 3918 | 11757 |
| 7e00a6cb | single-session-assistant | OK | OK | OK | 620 | 2990 | 12753 |
| 58470ed2 | single-session-assistant | MISS | MISS | MISS | 1926 | 3649 | 11446 |
| 1b9b7252 | single-session-assistant | OK | OK | OK | 1233 | 2460 | 4051 |
| fca762bc | single-session-assistant | OK | OK | OK | 1572 | 3888 | 12961 |
| ac031881 | single-session-assistant | MISS | MISS | MISS | 461 | 1012 | 2375 |

## Misses — flat

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- 720133ac (multi-session): What is the total cost of Lola's vet visit and flea medication? -> gold: '$75'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

## Misses — graph-window

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- 720133ac (multi-session): What is the total cost of Lola's vet visit and flea medication? -> gold: '$75'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

## Misses — graph-session

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

---

## Analysis (hand-written, appended after the run)

**The headline is a draw, and we publish it as one.** On raw,
unextracted chat histories, graph traversal expansion over BM25
seeds buys essentially nothing: graph-window ties flat exactly
(27/50) at 3.7x the context tokens, and graph-session nets a single
extra question (28/50) at 8.0x the tokens. Where the extra context
helps is the one place intuition says it should — multi-session
questions (graph-session 10/14 vs flat 9/14). Everywhere else it is
neutral: knowledge-update 6/8 for all three conditions,
single-session-user 6/7 for all three.

**Two categories defeat every condition, for metric reasons that
cut against all three equally.** Temporal-reasoning scores 3/13
across the board: those answers must be *computed* from dates and
durations, not located, so answer-string containment cannot credit
a context that contains the evidence but not the derived string.
Single-session-preference scores 0/3 across the board: the gold
answers are synthesised preference statements that appear nowhere
verbatim. The official LLM-judge scoring would credit some of
these; our deterministic protocol credits none, for anyone.

**What this bounds — and what it does not touch.** This run
deliberately uses none of OneFileBrain's fact machinery: no
extracted (entity, predicate, value) triples, no bi-temporal
windows, no supersession. Over raw chat, the graph degenerates to
"BM25 plus neighbourhood expansion", and neighbourhood expansion
mostly adds tokens, not answers. The sealed suites' margins
(304/304 vs 90/304; 7/7 vs 1/7 agent tasks) come from the extracted
fact layer — supersession closing stale windows instead of letting
stale chunks compete — which is precisely the layer this benchmark
cannot exercise, because LongMemEval histories are chat, not facts.
Read together, the two results say: the graph earns its keep when
memory is *structured as facts with validity*, and does not earn
it as a generic retrieval wrapper. We would rather publish that
boundary than a fourth self-authored win.

**It also validates the baseline.** Flat BM25 over 5 turns finds
the answer evidence in 27/50 third-party histories at ~1.3k tokens
per question. The flat baseline in our sealed suites is not a
strawman; on neutral ground it is genuinely strong, which is what
makes the sealed-suite contrast (same baseline, 90/304 there)
worth anything.

**Process note.** The first execution of this runner contained a
bug: Cypher relationship uniqueness in the chained `IN_SESSION`
pattern excluded each seed turn from its own session expansion
(graph-session initially read 26/50). The bug was found because
the result was non-monotonic, fixed with a regression test
(`tests/test_external_eval.py`), and the run repeated; the numbers
above are the corrected run. Both commits are in git history.
