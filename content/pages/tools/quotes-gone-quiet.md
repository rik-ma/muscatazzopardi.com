---
page: tools/quotes-gone-quiet
url: /tools/quotes-gone-quiet
browser-title: What's in the quotes nobody chased? A quote follow-up estimate
meta-description: Enter the proposals you sent in the last 18 months, your win rate, your average deal size and how many nobody followed up. You see an estimate of the work sitting with buyers who already know your firm.
og-title: What's in the quotes nobody chased?
# EDIT-THEN-SYNC. Prose master for src/pages/tools/quotes-gone-quiet.astro.
# Lines in {braces} are figures the page works out.
# The sums: quotes you didn't win = proposals × (1 − win rate); quotes nobody chased = that × the share nobody followed up;
# work sitting quiet = quotes nobody chased × average deal; share of all proposals nobody chased = quotes nobody chased ÷ proposals; what a chase might win back = that × your win rate.
# There is no currency sign on any figure.
---

# What's in the quotes nobody chased?

Tell me how many proposals you sent in the last 18 months and how they went. You'll see an estimate of the work sitting with buyers who already know your firm and haven't heard from you since.

When a client and I went through their quotes, the ones their team followed up with one call closed at 9%. The ones they called four times closed at 43%.

Your figures stay in your browser. I never see them.

## The example (what the page opens on) and what an owner can do with a result

Label: A worked example.
After the line about the firm: I've filled in its figures so you can see what the result looks like before you type anything. Clear them and put in your own. It takes a couple of minutes, and nothing you type leaves this page.
Outline button under it: Clear and use my numbers
Under the result: Copy a summary (the result as plain text, copied to the clipboard; after a copy: Copied. Paste it into an email or a message.)
Link beside it: Discuss these numbers → /contact?from=quotes-gone-quiet (the contact form then opens with one line about the tool; see contact.md)
Beside the label: A made-up firm with 18 million in revenue.
The example's figures: 120 proposals, 30% won, an average deal of 150,000 and 50% never followed up. It reads 6,300,000 in about 42 quotes, and about 1,890,000 back.

## The inputs

Field 1: Proposals you sent in the last 18 months
Field 2: How many of them you won (1% to 100%)
Field 3: Your average deal
Field 4: Of the quotes you didn't win, how many nobody followed up after 60 days (0% to 100%)

Before the figures are in: Fill in all four and you'll see it.

Errors: Type a whole number of proposals, from 1 to 5,000. / Type your win rate as a number from 1 to 100. / Type the amount in digits, like 20000 or 20k. / Type a share from 0 to 100.

## The result

{360,000} of work is in about {18 quotes} nobody chased, with buyers who already know your firm.

If a chase won them back at your usual win rate of {25}%, that's about {90,000}. These are estimates from your own figures.

One square for each proposal (past 40 proposals, one square for about {n}).
Key: Won / Nobody chased / Chased and lost / One square is one proposal

When nothing is quiet: By your count you won every proposal, so nothing is sitting quiet. / By your count somebody followed up on every quote you didn't win, so none of them has gone quiet. / By your count, fewer than one quote has gone quiet.

## The benchmark (opt-in)

Under the other actions, after the owner has typed (never on the example): How do you compare with other owners? Add your result to the benchmark, without your name. Once 50 owners have added theirs, this tool shows you how you compare with them.
Outline button under it: Add my result to the benchmark
The owner clicks it and a small panel opens under the result, with no box. The owner sends nothing until they click Send it.
Panel, first line: Here's exactly what I'd receive.
The panel lists these lines in plain text, the same lines the owner sends:
Tool: quotes-gone-quiet / Lost quotes nobody chased: {60}% (rounded to the nearest 10%) / Win rate: {25}% (rounded to the nearest 5%) / Revenue band: {Rather not say} / Country: my server reads it from your connection
Revenue question: Your firm's revenue, so I can compare you with firms your size (optional)
Revenue choices: Under 5 million / 5 to 10 million / 10 to 25 million / 25 to 50 million / Over 50 million / Rather not say
Small type: Before anything leaves this page, I round your figures into bands, so I never see your exact numbers, your name or your firm. Every owner's bands go into one pool. Once 50 owners have added theirs, you'll see how you compare with them here, and I'll publish the overall picture on the site.
Button (the only filled button, and only while the panel is open): Send it
Once the owner clicks: Sending…
If it fails: That didn't go through. Your result stays here. Try again in a minute.
If the owner's browser stops the Cloudflare check: This form uses a quick Cloudflare check that didn't load. If you block scripts from challenges.cloudflare.com, allow it and try again.
After the owner sends: Thank you. You're one of {n} owners in this benchmark so far. Once 50 owners have added theirs, run the tool again and you'll see how you compare. (From 50 owners the second sentence goes and the comparison shows.)
From 50 owners on, under the result: You against {n} owners
Two rows of eleven columns, 0% to 100%, labelled: Lost quotes nobody chased: you are at {60}% / Win rate: you are at {20}% (I group the win rate in tens for the drawing).
Under the squares: One square is about 1 owner in 10. The ink squares are your band.
The owner never sends a raw figure, a money amount, a name or an email, and my server adds the country.

## Without JavaScript

You need JavaScript switched on to use this estimate. You can do the sums on paper, with the figures from your quote log.

Quotes nobody chased = proposals × (1 − win rate) × share nobody followed up

Share of all your proposals nobody chased = quotes nobody chased ÷ proposals

Work sitting quiet = quotes nobody chased × average deal

What a chase might win back = work sitting quiet × your win rate

If you sent 40 proposals, won 25% and your average deal is 20,000, you lost 30. If nobody followed up on 60% of those, 18 quotes went quiet, with 360,000 of work in them. At your 25% win rate, a chase might win back about 90,000.

## What these numbers can't see

I've treated every quiet quote as one that could still wake up. Some of those buyers have bought from someone else, some have left the company, and a few were never going to buy. From these numbers I can't tell which, or which of those buyers would take your call because of how the first conversation went.

In a Growth Levers Audit I read your quote log with your sales lead and we pick out the ones worth a call. Someone in your firm then makes it, by name, and I show them how.

Link: See how the audit works → /work-with-me
Second link: Reactivation, one of the ten levers → /growth-levers#reactivation
Third link: More tools → /tools
