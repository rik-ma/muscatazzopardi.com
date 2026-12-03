---
title: "Do B2B homepages all sound the same?"
description: "I read the homepages of 300 B2B firms found through local search in the US and UK. 11% name the customer they serve in the headline, and 28% of headline pairs could swap."
draft: false
date: 2026-11-29
collected: 2026-11-28
sample: "Homepages of 300 B2B firms found through local search in the US and UK (150 in each country, seven trades), and 350 pairs of headlines from different firms in the same trade."
sampleSize: 300
covers: "2026-11-28"
measurement: "Homepage headline, subhead and top text read by script on 28 November 2026 and tagged by an AI model on five questions, with 30 firms checked by hand. A fixed list of 19 stock-phrase patterns counted across headline and subhead. 350 same-trade headline pairs judged by the model for whether the two firms could swap headlines unnoticed."
variables:
  - "Headline names the customer the firm serves"
  - "A number or proof near the top of the page"
  - "What the headline claims (seven types)"
  - "Stock phrases in the headline or subhead (a fixed list of 19)"
  - "Pairs of same-trade headlines that could swap"
links:
  - href: "/growth-levers"
    text: "See all ten growth levers"
related: position-and-reputation
order: 3
---

> **In short.** Of 300 B2B firms found through local search in the US and UK, 32 (11%) say in the homepage headline who they serve. In 28% of 350 pairs of headlines from different firms in the same trade, the two firms could swap headlines and a reader would not notice.

## What I'd make of it

I don't read any of this as a sign that the firms are bad at their work. I'd guess most of their business comes from people who already know them, and the words on their sites are the words their trade uses with suppliers. An engineer, an IT director and a freight buyer all say "solutions", "expertise" and "partner" when they talk about suppliers, so a firm that uses those words sounds fluent to its own buyers. A stranger who lands on the page reads the same few words on ten sites in a row. That is my reading of the pattern, and I haven't tested it.

<div data-fig="wall"></div>

The way out is cheap. Only 6% of the 300 put a result with a number in the headline, and 11% name a customer. A headline with a named kind of buyer or a number is hard to swap, because no other firm in the trade could say it. The owner usually knows both facts already: years in business, a client count, the kind of buyer you serve best.

<div data-fig="mock-header"></div>

A firm that wins on referral has little reason to say who it is for, because the person who recommends it has already said so. A website written once from a template keeps the safe words. A buyer who is a stranger reads the page cold, and the headline either tells them they are in the right place or doesn't.

<div data-fig="then-and-now"></div>

## How I counted

On 28 November 2026 I collected the homepage of 300 B2B firms and read each one's headline, subhead and top text. Every step ran by script, and I keep the firm list on my own machine because it names firms. Nothing here names one.

**The sample.** I searched Google for a trade and a city, for example "managed IT services firm Leeds", across seven trades: engineering consultancy, IT managed services, commercial fit-out and construction, industrial automation, logistics, professional services and marketing services. Ten US cities and ten UK cities, two result pages each, gave 3,042 results. I dropped directories, review sites, job boards, trade bodies, chains, list articles, consumer firms and duplicate domains, which left 1,558 domains. I fetched 480, and 455 loaded. After the checks below, I kept 300: 150 in the US and 150 in the UK, 18 to 22 for each country and trade.

**Tagging.** An AI model (DeepSeek V4.1 Flash) read each firm's headline, subhead and top text and answered five questions: is it a B2B firm, what does the headline claim, is there a number or proof near the top, does the headline name who the firm serves, and which stock phrases appear.

**A second check.** I didn't do the check myself. A separate AI assistant, working apart from the tagging model, tagged 30 firms drawn at random before seeing the model's tags. Agreement was 87% on the number question, 87% on the customer question and 67% on the claim type. The claim types blur at the edges, so I give round figures for them and don't rank two types that fall within a few points of each other.

**What the headline claims** (share of the 300, model tags)

| Claim | Share | Firms |
|---|---|---|
| Solutions or innovation | 20.0% | 60 |
| A plain description of the service | 18.0% | 54 |
| A named niche or customer type | 15.3% | 46 |
| Quality or excellence | 14.7% | 44 |
| Experience or years | 13.0% | 39 |
| People or partnership | 12.7% | 38 |
| A specific result with a number | 6.3% | 19 |

A number or proof near the top appeared on 127 of 300 homepages (42.3%), and 19 firms (6.3%) put a digit in the headline itself. I fixed a list of 19 stock-phrase patterns before counting. "Solutions" appeared in the headline or subhead of 19.7% of the homepages, "expert" or "expertise" in 13.0%, "experience" or "years of" in 12.7% and "partner" in 12.3%.

**The swap test.** For each trade I drew 50 random pairs of headlines from different firms, 350 pairs in all. The model judged whether the two firms could swap headlines with no change of words. I told it to answer no if a headline contains something only one firm could say: a place, a number, a named niche, a product. I made the test strict on purpose, and a looser test would give a higher share. 99 of 350 pairs (28.3%) could swap. I read 16 pairs myself and disagreed with none of the verdicts.

<div data-fig="swap-pairs"></div>

<div data-fig="swap-by-trade"></div>

**How you can check it.** Read your competitors' headlines for your trade and city and run the swap test by hand. The question is whether two firms could trade headlines and nobody would notice.

**Caveats.**

- Google ranking picked the sample, and it favors firms with a findable website. I learn nothing about firms that win work by referral and have a weak site.
- I could not verify who owns these firms, so I make no claim about it. I did not filter by size. In a check of 40 firms, 10 sat clearly inside 40 to 250 staff and 17 overlapped that range, so the sample leans small.
- Ten US and ten UK mid-size cities, and the UK firms are in England and Wales. Each trade has about 43 firms, so I don't read anything into one trade alone.
- One AI assistant checked 30 firms, and one model judged the swap test with no second opinion.
- When a firm builds its headline with JavaScript, my script reads a weaker headline. I dropped pages where I could only get the page title.
- Homepages change, and I fetched each one once, on 28 November 2026.
- I did not test why firms write the way they do.
