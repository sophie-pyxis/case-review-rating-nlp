**English** | [Português](pt-BR/mentoring.md)

# Mentoring guide: star rating from review text

Read the README first. Answer alone, then compare. Each question says what a good answer contains.

## Senior engineer

1. **The split by product was correct, and the score of 0.955 was still worthless. Why?**
   A good answer finds the copied texts, measures them (160 different texts, 100% seen in training) and proposes a check that runs on every push.
2. **Which constant is the honest baseline when the measure is the average miss?**
   The middle rating, not the most common one. A good answer computes both: 1.247 and 1.498 on the data of version 1.
3. **"Não superou as expectativas" (it did not meet expectations) gets five stars. Explain it with the pushes.**
   The words "superou", "as expectativas" and their pairs push up, and one "não" is too weak. A good answer also says why more pairs of words do not solve it in general.
4. **How do you test that no other field reaches the model?**
   Change the fields and compare the answers. Searching the source code for names is not a test.

## Principal engineer

1. **The language model has a better score in the table. Do you replace the word model?**
   Look at the paired interval: 0.015 stars, from -0.037 to 0.062. Then at the price: about 100 times the time and 9 times the memory. A good answer names the test size that would settle the question.
2. **How would you build a test that you trust with 300 labels?**
   New products only, two readers for a part of the texts, an interval over products, and no setting chosen on the test.
3. **The abstention rule works on average. Where does it fail?**
   It fails where the model is wrong and sure, such as irony, and where the chances are not honest, such as after a change of shop. A good answer adds a random sample of answered texts for people to check.
4. **Why was CRC32 a bad choice for two splits?**
   It is linear: two prefixes change the result by a fixed amount, so the splits depend on each other.
5. **What do you log in production, and for how long?**
   Share of known words, share answered, stars given, version of the model. Not the text, unless there is a reason, a period and an owner.

## Principal architect

1. **A director wants synthetic data instead of labelling, because it is cheaper. What do you answer?**
   Show the price of each: 4,000 synthetic reviews miss by 1.10 stars, 200 real labels by 0.98, 1,000 by 0.74. Say what synthetic data is still good for: finding which difficulty hurts, and testing the pipeline.
2. **Who owns the meaning of "three stars"?**
   A person in the business, with a written instruction and a version. When two readers disagree, the ceiling of the model is their agreement.
3. **The public corpus forbids commercial use. What does that change?**
   Separate folder and licence, no weights from it in the product, and a plan for your own labels. A good answer asks a lawyer about the limits, and does not guess.
4. **When do you stop improving the model?**
   When a wrong rating costs less than the next improvement. A good answer has the cost of a wrong rating, or says how to find it.

## What the levels have in common

| Level | Expect |
|---|---|
| Senior engineer | A correct solution, its tests and the ways in which it fails |
| Principal engineer | The refused option, what breaks at ten times the volume, and the cost |
| Principal architect | Who owns the decision, when to look at it again, and what it asks from other teams |

## The same idea in other repositories

Read the two decisions side by side. The idea is the same, and the reasons are not.

| Idea | Here | There |
|---|---|---|
| Doubt goes to a person | [0008](adr/0008-abstain-when-in-doubt.md) | [ADR Hub: the person decides](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/adr/0013-the-person-decides.md) |
| A better score is not enough to adopt a model | [0007](adr/0007-optional-language-model.md) | [LoL line-ups: no pair effects](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/adr/0007-no-pair-effects.md) |
| Say what invented data can prove | [0006](adr/0006-real-reviews-as-judge.md) | [LoL line-ups: simulated matches only](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/adr/0008-simulated-matches-only.md) |

**Compare.** Here a person receives the texts in doubt; in ADR Hub a person receives at most five questions at a time. How would you choose that limit for this case?

Which level would each decision have in your company, and who would approve it? The [decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) of ADR Hub helps you to answer.

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this repository.
