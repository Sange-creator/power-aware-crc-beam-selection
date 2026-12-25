# The full story so far

**Project:** choosing the right beam for a car in a city the system has never seen. **Date:** 23 December 2026.

This document explains everything we have done, what came out, what we still have, and what is left. It assumes no background. Every number comes from a report in the project folder, and section 17 says which one.

## 1. The whole project on one page

**The goal.** Train a model on many cities. Take it to a new city, such as Pokhara. Give it the building map and a few local measurements. It should then tell the tower which beams to try first.

**Where we are.**

| Part | State |
|---|---|
| Real data for testing | Done: 12 real recordings on disk, all used. The last one was opened once on 24 December and the test passed |
| Simulated cities for training | 17 cities and 51 towers ready |
| First city model | Trained and tested. It failed its test |
| Why it failed | Several causes found and fixed. So far that has not been enough |
| Second city model | Trained and checked. Better than every other method, but it narrowly failed its pass mark |
| Test on locked cities | **Pokhara: passed** on 23 December, in simulation. Bharatpur and Butwal were used for another test, which failed as a pair. Seven are still closed |
| Short paper (a letter) on the limits of beam prediction | Draft complete, 4 pages. Needs your details and your reading |
| Main journal paper | Second draft complete, 6 pages, about real recordings with the classical method. Needs your details, your reading and a journal |

**The three most useful things we learned**

1. The "exact best beam" cannot be predicted reliably from position. Two cars at the same place agree on it only 18 to 41% of the time.
2. Asking for a beam that is *almost as good* as the best makes the list of beams to try 2 to 4.7 times shorter. The cost is a small loss of power.
3. Simple methods are very strong. Several of our own ideas lost to them, and we wrote that down each time.

**The honest summary.** In simulation, learning from many cities helps in a city never seen before, if we also take local measurements there. But a well-tuned classical method does this as well as our neural network. So the paper should be about that method and its safety rule, not about a neural network. On real recordings no single position method is always best. But at all six real sites, position plus a few local measurements plus our safety rule needed fewer beams than searching without them, with misses below 9%.

## 2. The problem, from zero

Fast 5G and 6G networks can use very high radio frequencies, called **millimetre waves**. They carry a lot of data, but they are weak and walls block them. So the tower does not send in all directions. It squeezes the signal into a narrow **beam**, like a torch.

![A tower, a car and a building](full_story/problem.png)

The tower must point the torch the right way. The simple solution is to try every beam and keep the strongest. We call that a **full sweep**. It costs time, and cars keep moving. With 64 beams it is slow. With 256 it is much worse.

**Our idea:** use what we already know, such as the car's position and the city map, to guess a few good beams. Try only those.

**Why a new city is hard**

- If the tower can see the car, the answer is easy: point at the car.
- If a building is in the way, the signal arrives by bouncing off a wall. The best beam then points at the wall.
- Which wall? That depends on the buildings, and every city is different.

**What counts as success.** We say a beam is *good* if it is within **1 dB** of the strongest one. That means at least about 80% of the best power. If no beam we tried is good, that is a **miss**. We usually allow at most 10% misses. Then we count how many beams we had to try. Fewer is better.

## 3. The main goal, and how we lost it

The goal was always a model for an unseen city. This is what happened on the way.

![The path of the project](full_story/journey.png)

- We tested the first city model on 20 December. It failed its test.
- Our rule said: if it fails, stop making it bigger. That rule was right.
- The mistake came next. Instead of asking *why* it failed, the work moved to other questions about real data for three days.
- Those questions gave the letter. They did not move the main goal forward.
- You noticed this on 23 December. The city model is now the main work again.

**A note on names.** "Week 1" to "Week 13" are names of experiments, not calendar weeks. All records run from 18 to 23 December. Later experiments are called E0 to E17 (real data) and G0 to G4 (city model).

## 4. The data

We use two kinds of data and never mix them.

**Real data: measured in the street**

| Data | What it is | How we used it |
|---|---|---|
| DeepSense recordings 1, 2, 3, 4, 7 | Cars driving past real towers in Arizona, USA. 60 GHz, 64 beams, GPS | Building and testing ideas |
| Recordings 8 and 9 (one tower), and 5 | Same project, other places | Final test in Week 8. Later used again with fixed settings |
| Recordings 32, 33, 34 (College Avenue) | Another street in Tempe, Arizona | One final test in E4. Later used again with fixed settings |
| Recording 6 | Small, 12 drives | Its beam data is still unopened |
| Northeastern University 5G data | Reports from phones on real commercial networks | One check in E13 |

**Simulated data: computed from city maps**

A program called a *ray tracer* follows radio waves as they travel and bounce between buildings. We use DeepMIMO, a public collection. It has 28 GHz signals; we compute 256 beams from it.

| Group | Cities | Use |
|---|---|---|
| Training, 11 cities | New York, Chicago, Houston, Phoenix, Philadelphia, Miami, San Diego, Santa Clara, Fort Worth, Charlotte, Indianapolis | The model learns here |
| Choosing, 4 cities | Los Angeles, Dallas, Austin, Denver | We compare models here |
| Checking, 2 cities | San Francisco, Columbus | One final check of the chosen model |
| **Locked, 10 places** | **Pokhara**, Bharatpur, Butwal, Seattle, Oklahoma City, Boston, Barcelona, Hong Kong, Lima, a second part of San Francisco | Nobody has looked. Kept for the last test |

Each of the 17 cities has 3 towers, so 51 towers in total. After the choice is made, the model is trained again on all 15 cities of the first two groups.

**Two important limits**

- All 17 cities are in the USA. Pokhara looks different. We planned training cities in Nepal, India and elsewhere, but they are not built yet.
- There are no real measurements in Pokhara that we know of. A Pokhara test will be a simulation, and the paper must say so.

## 5. How we keep the tests fair

| Rule | Why |
|---|---|
| Write the rules and the pass mark **before** running | So we cannot move the goalposts later |
| Split by whole drives, never by single rows | Two rows from one drive are almost copies. Mixing them would be cheating |
| Recordings that share a tower count as one place | Otherwise a "new" place is not new |
| For the city model, a whole city is in one group only | The test must be a truly new city |
| Keep some data locked | We need something unseen for the last test |
| Always compare with simple methods | A complicated model must earn its place |
| Report failures | Several of our ideas failed. They are all in the records |
| Label simulated results | A simulation is not proof about the real world |

**The safety method.** We use *conformal calibration*. In simple words: make a few full sweeps at the new place. For each one, see how far down the model's list the first good beam was. Then choose the list length so that about 9 out of 10 cases are covered. It works even if the model is poor. A poor model only makes the list longer.

## 6. The story, part 1: real streets, position only (Weeks 1 to 13)

### Weeks 1 to 3: can a model from one street work in another?

- **We asked:** if we train on some streets, does it help on a new street?
- **We did:** compared the trained model with a very simple method, called *nearby measurements*. It copies the beams measured closest to the car.
- **We found:** the trained model did not clearly win. Without any fixing it was worse than ignoring the car's position.
- **We also learned:** spread the few measurements along the road. Putting them all in one spot is worse. Raw GPS also misled us at first, so we changed to the corrected GPS.
- **Meaning:** position alone does not tell a model where the buildings are. This is why we later added maps.

### Weeks 4 to 7: lists with a safety promise

- **We asked:** how long must the list be to keep misses under 10%?
- **We did:** split 15 local sweeps into 6 for ranking the beams and 9 for setting the list length.
- **We found:** misses stayed around 10% or below, but lists were long, about 30 to 40 of 64 beams. Making the list longer for hard spots and shorter for easy spots saved 3 to 6 beams at two of three towers.
- **We also found:** a list length copied from another tower can be wrong, too short at one tower and too long at another.

### Week 8: the first test on locked data

- **We did:** fixed the method, then ran it once at a tower we had never used.
- **We found:** 8.8% misses, with 26.4 beams against 34.9 for the plain version. It passed.
- **Limit:** it was one tower, 115 m from a tower we had used before.

### Weeks 10 to 13: the bad news

- A simple search needs no model: try every 4th beam, then the neighbours of the best one. It uses **20 beams** and almost never misses.
- That beat our lists.

![Our lists against a simple search](full_story/lists.png)

- **Meaning:** on this real data, neighbouring beams overlap a lot, so simple search is easy. A smart model has little room to help.

## 7. The story, part 2: strict checking (audit, E0 to E10)

On 22 December we checked the whole project as if we were hostile reviewers. We found 15 problems in our own claims, and more later. The list now has 26 entries. The main safety method was correct, but several claims were too strong.

### E0 to E7: read a few beams first, then predict

- **The idea:** read every 8th beam (8 readings). A small network looks at them and says which others to try. The phone standards group, 3GPP, studies the same idea.
- **It looked good:** about 15 readings, with 1 to 2% misses.
- **E3:** in simulation it beat one simple search at 50 of 51 towers.
- **E4, College Avenue:** we ran it once on the locked street. It kept misses under the 2% target (1.6% and 0.7%). Calibrating cheaply from phone reports failed.
- **Then a strict review found a gap:** we had not tried enough simple searches. Better ones needed only 17 readings, then only 13.

### E8 and E9: the strongest simple search against the strongest networks

- We compared networks with 925 different simple searches.
- Networks saved 3 readings at tower A, 2 at tower B and none at tower E.

![Networks against simple searches](full_story/e9.png)

- Both sides were picked after seeing the results, so real performance would be a little worse.
- **Meaning:** a gain of 0 to 3 beams is too small for a strong paper.

### E10: is it dangerous to copy settings from another tower?

- We had claimed that it is unsafe in general. With realistic noise added, it clearly failed at only **one of three** towers.
- So we withdrew the general claim. Setting the length with local sweeps stayed safe at all three.

## 8. The story, part 3: the label problem (E11 to E17)

This is our best finding on real data.

### E11: is the "best beam" even a stable answer?

- **We asked the data:** when two cars pass the same place, is the same beam the strongest?
- **Answer:** only 18 to 41% of the time.
- **Why:** the second-best beam is typically only 0.05 to 0.21 dB weaker. Tiny changes swap the winner.
- **What follows:** any model that sees only position has an upper limit on its score. No bigger network can pass it.

![The limit on naming the exact best beam](full_story/ceiling.png)

We fixed our predictions first and then repeated the test on six other recordings. The main ones held in all six. A smaller one, about stopped cars, held in two of three.

### E12 to E15: where does this matter, and where not?

- **E12:** with 16 wider-spaced beams instead of 64, the limit rises from 42–64% to 65–89%. So overlapping beams cause much of the problem.
- **E13:** in today's commercial 5G, with wide beams, the best beam usually stands out. The problem is mainly for narrow, closely spaced beams.
- **E14:** measuring twice gains almost nothing, so we dropped that idea.
- **E15:** one published paper reports 82 to 90%. By its own description, its model also reads the beam powers, so our limit does not cover it.

### E16 and E17: ask for a good beam, not the exact best beam

- If the list only needs a beam **within 1 dB**, it becomes 2 to 4.7 times shorter.
- The power lost is small: 0.1 to 0.42 dB on average.

![List lengths for two different goals](full_story/named.png)

- For 8 of 11 recordings, this list is shorter than *any* position-only list for the exact best beam could be.
- **Limits:** this falls to 4 of 11 with 16 beams, with a 5% miss target, or with a stricter 0.5 dB rule.
- Our own new method in E16 failed its test and was dropped.

These results are in the letter.

## 9. The main goal: a model for an unseen city (G0 to G4)

Everything in this section is **simulated**.

### G0: is there room for a model to help?

- With 256 narrow beams, a simple search needs about **55** tries. A nearly perfect model would need about **4**.
- So yes, there is a lot of room here. This is very different from the real 64-beam data.
- We also tried to prove a mathematical minimum. It failed our check and we withdrew it.

### G1: the first city model

- **We did:** trained a network on 6 cities. It saw the building map and the car's position. We tested it in Columbus and San Francisco.
- **Pass mark:** at least 30% fewer beams than a search without a model, in both cities.
- **Result:** 23% in Columbus and 5% in San Francisco. **It failed.**

![Result of the first city model](full_story/g1.png)

- The orange bar matters most. Copying from 19 nearby measurements beat our trained model in both cities.

### Why it failed (found on 23 December)

| Problem | Explanation | Fix |
|---|---|---|
| It missed the easy cases | About 26% of cars can be seen by the tower. For them the answer is simply "point at the car". The model named the best beam only 0 to 4% of the time | Give the model this geometry directly |
| Its map was too small | It covered 128 m each way. 18% of cars were outside it | New maps cover 256 m each way |
| An input was missing | The plan listed tower height, but the code did not use it | Height is now used in the geometry |
| Cars with no signal were counted | About 12% of cars had almost no signal and counted as success for every method | Removed |

### G4: the second try

We compare several models in the same test, together with strong simple methods.

| Method | Idea in one line |
|---|---|
| Point at the car | Ignore buildings |
| Nearby measurements | Copy what was measured close by |
| **Point if visible, else nearby** | Use the map to see if the tower can see the car. This is the simple method to beat |
| Old map network | The first model, with a larger map |
| Image network (U-Net) | Treat the map as a picture, as other papers do |
| **RayNet (our new design)** | For each beam, look at what lies along its path |

**How RayNet works.** Instead of memorising a map, it asks the same questions about every beam. How far does it travel before it hits a wall? Where would that wall send it? Can the car be seen from there? The same rules hold in every city, so we expected this to carry over better. It also takes local measurements as input, so that it can adapt without new training.

![How RayNet works](full_story/raynet.png)

### What happened (23 December)

**First version: failed.** RayNet lost to a simple method. The reason was memorising. It recognised each training tower by its walls and remembered the answers. In training cities its first pick was good for 51% of blocked cars. In new cities it was 7%.

**The repair: Ray2.** We turned and stretched the training towers at random, sometimes hid the map, made the network smaller, and let it start from the nearby measurements. We allowed ourselves three rounds of changes on the four choosing cities. Ray2 needed 24.4 beams there, against 28.4 for the best simple method.

**The pass marks for the final check** (San Francisco and Columbus, fixed before training):

1. At least 30% fewer beams than the best search without a model, in both cities.
2. At least 10% fewer than the best simple method, in both cities and with fewer beams at 5 of 6 towers.
3. Misses at 10% or below, allowing for chance.
4. Mark 2 should also hold with only 6 local measurements.

**Final check: it narrowly failed.**

![Final check of the city model](full_story/g4.png)

| Pass mark | San Francisco | Columbus | Result |
|---|---|---|---|
| 1. 30% fewer than searching without a model | 52% | 77% | Passed |
| 2. 10% fewer than the best simple method | **9.6%** | 23% | **Failed** |
| 3. Misses at about 10% or less | 9.2% | 7.1% | Passed |
| 4. Mark 2 with only 6 local measurements | 3% | 21% | Failed |

We do not move the mark, even for 0.4 points. So for now **the simple method is our method**, and we do not claim that learning helps.

**What we learned after the check**

- **More cities help.** With 3, 6, 10 and 15 training cities the model needs 18.1, 17.8, 16.3 and 15.2 beams. The line is still going down.
- **GPS errors are a serious problem.** With a 3 m error, the model is no better than the simple method. It was never trained with such errors, so this may be repairable.
- **A poor map is not a big problem for the model.** With 20% of the buildings missing it needs only 2% more beams. With all building heights unknown, as in much of Nepal, 4% more.
- **The map helps a little:** 3 to 9% fewer beams than the same model without a map.

## 10. What we have in hand

**Findings we can defend**

| Finding | Strength |
|---|---|
| The exact best beam is unstable, which limits every position-only model | Strong. 11 real recordings, repeated with fixed rules |
| Asking for "within 1 dB" gives lists 2 to 4.7 times shorter | Good. 11 recordings, but the comparison was chosen after seeing data |
| Setting the list length with local sweeps keeps misses under control | Good, but this is known theory. We confirm it |
| Simple searches are as good as networks, or nearly, on this real data | Good. Three towers |
| With 256 narrow beams there is much more room for a model | Simulation only |
| "Point if visible, else copy nearby" tries 46% and 70% fewer beams than searching without a model | Good, but simulation only. Two cities, six towers |
| Our city model is better still, by 14% on average | Promising, not proven. It missed its pass mark |

**Claims we withdrew**

| Old claim | Why it fell |
|---|---|
| "72 to 75% fewer readings" | It compared with trying all beams. A simple search does better |
| "Copying settings from other towers is unsafe" as a general rule | It failed at one of three towers |
| "Our network beats simple search" | Better simple searches closed most of the gap |
| Our mathematical minimum for searches | One assumption was wrong |
| "The simulation matches the real streets" | Two checks failed. We never claim this now |

**Things that exist on disk**

- A 4-page letter draft, with figures and a script that rechecks most of its numbers.
- Code, rules and results for every experiment, in git with more than 100 saved steps, on private GitHub.
- 17 simulated cities, prepared for training.
- Lists of all decisions, all errors, all data and all related papers.

## 11. Is it good enough?

| Question | Honest answer |
|---|---|
| Is the testing careful enough? | Yes. This is the strongest part |
| Is the letter ready to send? | Not yet. The draft is complete, but it needs you and some final reading |
| Is it ready for a top journal? | No. That needs a city model that works |
| Do we have enough real data? | It is thin. The beam results all come from one data collection in one area |
| Is the idea new? | In our search we found no paper that joins a building map, a few local measurements, an unseen city, a miss-rate promise and a comparison with simple local methods. Parts of it exist. We must keep checking |
| Will the second model work? | Partly. It beat the simple method by 9.6% and 23%, but needed 10% in both cities |

## 12. What is left to do, in order

### Track A: the city model (main goal)

| Step | What | State |
|---|---|---|
| A1 to A5 | Compare models, improve the best, final check, test with fewer cities | **Done.** Narrowly failed |
| A6 | Test with damaged maps and wrong positions | **Done.** GPS errors hurt, bad maps hardly |
| A7 | Train with GPS errors included | **Done.** With a 3 m error the model now needs 12% fewer beams than the simple method, in the four choosing cities |
| A8 | Get many more, more varied cities, including Nepal. Then repeat the check on cities never used before. After that, write the rules for the locked test | 20 more cities downloaded. 13 could be used for training, but saved only 0.8% (we asked for 2%). So the 5 closed cities stay closed. We then checked our own simulation program (Sionna) against DeepMIMO on the same streets in New York. Visible cars agree (91%), blocked cars do not (23%, we asked for 40%). So we asked: is our model still better in Sionna? Yes, in New York, a city it never saw: 18% fewer beams than the simple method. This came after we repaired a flaw in how we set the list length, so it still needs a fresh test. We then built 12 own cities with Sionna, trained and froze the model, and tested it once in Biratnagar: first reported as 13% fewer beams than the simple method, 8.4% after a repair of our calibration, so just short of the 10% mark. Darjeeling had to be dropped because its map was almost empty |
| A9 | Run Pokhara once | **Done, passed.** After a repair: 18.4% fewer beams than the best simple method (first reported as 21.5%), better at all 9 towers, 9.0% misses. The map itself helped only 3%; the model mostly learned to use the local measurements well |
| A9b | Compare with a stronger classical method that uses the same local measurements | **Done.** It needs 27.5 beams in Pokhara, our network 27.7. So the network is not needed |
| A10 | Look for real measurements that include buildings blocking the path | Open. This is the hardest gap |
| A11 | Write the main journal paper | After A9 |

### Track B: the letter (almost done)

| Step | What | Who |
|---|---|---|
| B1 | Read the 4-page draft | You |
| B2 | Give author names, universities and funding | You |
| B3 | Decide on code release and the statement about AI use | You |
| B4 | Finish reading three related papers in full | Me |
| B5 | Confirm the page limit and format of the journal | Me |
| B6 | Send it | You |

### Track C: small open items

- Two email drafts wait for you: one asks a group in Sacramento for repeated measurements, one asks the authors of a paper about their inputs.
- Recording 6 is still closed. You decide if and when it is used.

## 13. Risks, in plain words

| Risk | What we do about it |
|---|---|
| The new model does not beat "point if visible, else nearby" clearly enough | This happened, narrowly. We say so. The simple method becomes the result |
| It works in US cities but not in Pokhara | Add training cities with similar streets before the locked test |
| Simulation is not reality | Label it clearly. Look for real data with blocked paths |
| Maps can be wrong or old | Tested. Missing buildings and unknown heights hardly hurt the model |
| Someone publishes the same idea first | Check new papers before each big step |
| We drift away from the goal again | Each new experiment must say how it helps the unseen-city model |

**Computer needs.** Everything so far ran on your laptop (Apple M1, 8 GB). Training RayNet on 11 cities took 7 minutes. A bigger computer may be needed only if many more cities help.

## 14. Hard questions a reviewer will ask

| Question | Our answer today |
|---|---|
| "Why not just try every 4th beam?" | On our real 64-beam data, that is a good answer, and we say so. With 256 narrow beams it costs far more |
| "Is this only simulation?" | The city part, yes. The label findings use real data |
| "Does the model beat simply copying nearby measurements?" | Yes, clearly. But against our best simple method it missed the pass mark |
| "Did you tune on the test data?" | The locked cities have not been opened. Used recordings are listed as used |
| "San Francisco and Columbus were seen before" | True, by the first model. So they are a check, not the final proof |
| "Is conformal calibration new?" | No. We use it, we did not invent it |
| "Three towers per city, all in the USA?" | A real weakness. More varied cities are step A8 |

## 15. Technical settings, for a collaborator

| Setting | Real data | Simulated cities |
|---|---|---|
| Source | DeepSense 6G | DeepMIMO version 4 |
| Frequency | 60 GHz | 28 GHz |
| Tower antenna | 16 elements in a line | 64 elements in a line |
| Beams | 64 | 256, over 60 degrees to each side |
| Tower height | Not given in our files | 6 m |
| Car position | GPS on the car | Exact, from the simulation |
| Building map | Not used in the main results | 512 × 512 m around the tower, 2 m per cell |
| Weak signals | Used as recorded | Cars more than 25 dB below the tower's middle value are removed |
| Good beam | Within 1 dB of the best | Within 1 dB of the best |
| Allowed misses | 10%, and 2% in E1 to E10 | 10% |
| Local sweeps | 15 or 25 in the early weeks, mostly 55 in E1 to E7 | 0, 6 or 25 for the method, plus 19 to set the limit |

## 16. Every experiment in one table

| Name | Question | Outcome |
|---|---|---|
| Week 1 | Where should we measure? | Spread the points along the road |
| Week 2 | Does a one-street model transfer? | No |
| Week 3 | Does correcting the direction help? | Partly. It missed its pass mark |
| Week 4 | Can we borrow a list length? | Risky, in a small trial |
| Week 5 | How to split 15 sweeps? | 6 for ranking and 9 for the list length |
| Week 6 | Longer lists only for hard spots? | Works at two of three towers |
| Week 7 | Who gets the misses? | Cars far from any measured point |
| Week 8 | Does it hold on locked data? | Passed, at one tower |
| Week 9 | Is the locked data independent? | Data check only |
| Week 10 | Are hard cases served better? | No, claim dropped |
| Week 11 | A separate promise per distance group? | Works, but the lists are much longer |
| Week 12 | Do simple searches do better? | Yes. 20 beams, almost no misses |
| Week 13 | Can we calibrate a search? | It is safe, but saves nothing |
| Gate 0, 0b | Does our simulation match real streets? | No, failed twice |
| P0, L2 | Do the main claims survive changes? | Mostly. Later narrowed by the audit |
| G0 | Is there room for a model? | Yes, at 256 beams |
| G1 | First city model | Failed its pass mark |
| G2 | A promise for every single tower | Safe, but not more efficient. Numbers are provisional |
| E0 | Recompute with mistakes fixed | Main pattern stayed |
| E1 | Read 8 beams, then predict | Promising then, weaker after stronger comparisons |
| E2 | Set the limit from phone reports | Safe, but costly as planned |
| E3 | Same on 51 simulated towers | Beat one simple search at 50 |
| E4 | Final test on College Avenue | Main pass marks held, some narrowly |
| E5 | A separate limit per signal level | Works, but costs 9 to 19 more readings |
| E6, E7 | Questions from practice reviews | Limits found and written down |
| E8 | Network against 925 simple searches | Failed its pass mark |
| E9 | Stronger networks | Save 3, 2 and 0 readings |
| E10 | Is borrowing unsafe, with noise? | At one of three towers |
| E11 | Is the best-beam label stable? | No. Our main finding |
| E12 | Does wider spacing help? | Yes, a lot, but not fully |
| E13 | Does this occur in commercial 5G? | Much less |
| E14 | Does measuring twice help? | Almost nothing |
| E15 | Why does one paper score higher? | Its model also reads beam powers |
| E16 | Our new list method | Failed. A simple version works well |
| E17 | Is the letter's result stable? | Stable to matching distance, not to stricter targets |
| G4 | Second city model | Better than every rival, but narrowly failed its pass mark |
| G9 | Model from 12 own cities, tested in Biratnagar | First reported as met. After a repair the saving is 8.4%, so **not met** |
| G10 | The same frozen model in Pokhara, opened once | Passed: 18.4% fewer beams than the best simple method after a repair, 9 of 9 towers |
| G11 | A strong classical method against our network | Equal in Pokhara. The network is not needed |
| G12 | The classical method on real recordings | First reported as better at 2 of 3 sites. Site A was later corrected: a well-tuned rival is equal there |
| G13 | Same method, fixed settings, three more real sites | Better at 2 of 3, worse at College Ave. No reliable edge over simpler position methods. All of them beat searching without position at 6 of 6 sites, except pointing at one site |
| G14 | Is it enough to copy the search length from other sites? | Usually yes (5 of 6 sites), but 27% misses at the sixth. Dropped as a main claim |
| G15 | Rivals that also use local measurements | Position still wins at 5 of 6 real sites |
| G16 | Fewer measurements, noise, time order | Noise is fine. In time order the miss target breaks at 3 of 6 sites |
| G17 | One new measurement per passing car | Repairs it at 5 of 6 sites |
| G18 | Which part of the method helps | Position list, even first grid and climb are needed together |
| G19 | Other targets | Holds for 5% and 0.5 dB, fails for 3 dB |
| G20 | A test at the last unread real site, first design | Not run. The site has 12 drives, this design needs 45. See G26 |
| G21 | Why does the method fail over time at site B? | Mostly a fault in one recording: positions 6.5 m out of step |
| G22 | Everything repeated without that fault | Position helps at 6 of 6 sites, 11 to 37% fewer readings |
| G23 | Use every local measurement twice | 7 to 18% shorter, but no proven safety |
| G24 | Other ways to renew the measurements | Keeping all old ones for the map is 9% shorter and as safe |
| G25 | Main result rebuilt with new code | Same results on the same data; more repeats lowered the top saving from 41 to 37% |
| G26 | The last unread real site, opened once with a smaller design | **Passed.** 47% fewer readings, 3.1% misses, 12 drives |
| G27 | Three checks for the referees: uncertainty, link speed, learned rivals | The saving is real at all six used sites. But against a good fixed search it adds only about 3% link rate at best, and it needs more rounds of feedback (3.3 against 2.0) |

## 17. Where each number comes from

| Topic | Report |
|---|---|
| Weeks 1 to 13 | `Week1/REPORT.md` to `Week13/REPORT.md` (Week 9 was a data check only, with no report) |
| Reading a few beams, then predicting | `BM/E0` to `BM/E7` |
| Networks against simple searches | `BM/E8`, `BM/E9` |
| Copying settings from other towers | `BM/E10` |
| The label limit and beam spacing | `BM/E11`, `BM/E12` |
| Commercial 5G, repeated sweeps, published scores | `BM/E13`, `BM/E14`, `BM/E15` |
| Shorter lists | `BM/E16`, `BM/E17`, letter in `paper/label/main.pdf` |
| Room for a model, first city model | `Paper2/G0`, `Paper2/G1` |
| Second city model | `Paper2/G4` |
| Mistakes and corrections | `docs/ERRATA.md` |
| Decisions, diary, data, related papers | `docs/DECISIONS.md`, `docs/LOG.md`, `docs/DATA.md`, `docs/LITERATURE.md` |

## 18. Small dictionary

| Word | Simple meaning |
|---|---|
| Beam | One direction in which the tower sends its signal |
| Full sweep | Trying every beam once at one place |
| Reading | Measuring one beam once |
| dB | A way to compare power. 1 dB less is about 20% less power |
| Miss | None of the beams we tried was within 1 dB of the best |
| Line of sight | The tower can see the car, with nothing in between |
| Model, network | A program that learns from examples |
| Training | Showing the model many examples so that it learns |
| Calibration | Using a few local sweeps to set a safe list length |
| Baseline | A simple method that we compare with |
| Simulated | Computed by a program, not measured |
| Locked data | Data nobody looks at until the final test |
| Protocol | The rules, written before the experiment |
| Pass mark, gate | The result needed to continue, fixed before running |
| Unseen city | A city the model was not trained on |
