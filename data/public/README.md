**English** | [Português](README.pt-BR.md)

# Real reviews: a sample of B2W-Reviews01

**Licence of this folder: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), not MIT.** You may copy, share and adapt this file for non-commercial purposes, with credit and under the same licence. For a commercial use, delete this folder: the generator and the synthetic tests still work, and the commands that need real text say what is missing.

**Credit:** B2W Digital. Real, L., Oshiro, M. and Mafra, A. (2019). *B2W-Reviews01: an open product reviews corpus*. STIL 2019. Official source: <https://github.com/americanas-tech/b2w-reviews01>. The licence text in its README was read on 25 December 2026.

**File:** `reviews.csv`, 4,017 reviews of 1,873 products, with the columns `product`, `stars`, `recommends` and `text`.

**What was changed**

| Change | Why |
|---|---|
| Reviewer number, gender, birth year, state and date were not copied | They describe people, and the model must not use them |
| Product numbers were replaced; names, brands and categories were not copied | The study needs groups, not products |
| Texts with contacts, long numbers, documents, or words that announce a name were left out | The corpus has the exact words of customers |
| Texts over 600 characters were left out | Long texts tell personal stories more often |
| Whole products were drawn at random, with at most 30 reviews each | One famous product must not fill the sample |

The filter is a set of patterns, not a proof: a first name may still be in a text. If you find one, open an issue and the row will be removed.

**Repeat it:** download the official CSV and run `python -I tools/sample_public_data.py path/to/B2W-Reviews01.csv`. The script checks the SHA-256 of the file first.
