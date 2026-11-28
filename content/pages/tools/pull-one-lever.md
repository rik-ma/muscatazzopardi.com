---
page: tools/pull-one-lever
url: /tools/pull-one-lever
browser-title: Pull one lever: a four-quarter growth game for owners of B2B firms
meta-description: A short game for owners of B2B firms. You run a made-up firm with 19.2 million in revenue for four quarters, pull one growth lever a quarter and deal with what you didn't plan for. I invented every number.
og-title: Could you grow a firm with one lever a quarter?
# EDIT-THEN-SYNC. Prose master for src/pages/tools/pull-one-lever.astro.
# A game. Tarrow & Finch is a made-up firm and I invented every figure. There is no currency sign on any figure.
# Lever, group, cross-cutter and choice names come from src/data/levers.ts and are not repeated here.
# Lines in {braces} are figures or names the page works out. The sums are in src/scripts/tools/lever-game.ts;
# the design and the balance runs are in C:/Claude/RMA/Site/redesign/game/design.md.
# The game never shows how the audit chooses a lever.
# Version 2, after the outside play-test: targets on show, causes in every recap, a second pull hands a lever to
# the team, the challenge link, the replay and the result card.
---

# Pull one lever

You run Tarrow & Finch for a year. Each quarter you pull one of the ten growth levers and deal with one thing you didn't plan for. After four quarters you see what you did to the firm.

It's a game. Tarrow & Finch is a made-up firm and I invented every number.

## The firm

Heading: Tarrow & Finch

A made-up firm that installs and services factory equipment.

Revenue last year: 19.2 million
Gross margin: 38%
Your biggest client, of 24: 30%
Delivery: 92% full
Your hours for growth this year: 260
Cash for growth this year: 500,000

You start four in five sales conversations and close nearly all of them. Your largest clients call you first.

## The choice

Heading: First, choose what the growth is for

Under each choice's own line, the target:

Earn more without getting bigger: To win, add 450,000 of gross profit a year by quarter four, with nobody hired.
A bigger firm: To win, add 1.5 million of revenue a year by quarter four.
A safer firm: To win, grow your other clients until the biggest is 27.5% of revenue or less. Today they are 30%.
A firm that runs without me: To win, take the average of three numbers from 20% to 40%: who starts the conversation, who closes, and who your clients call first.

Button: Start the year

## A quarter

Heading: Quarter {1} of 4

Your target. {+1.5 million of revenue a year.} {So far: +648,000.}

The target, by choice:
+450,000 of gross profit a year, with nobody hired. So far: {+120,000}.
+1.5 million of revenue a year. So far: {+648,000}.
27.5% of revenue or less from your biggest client. Now: {29.1%}.
An average of 40% across your three numbers. Now: {28%}.

Figures: Revenue, a year at this pace / Gross profit, a year at this pace / Your hours left / Cash left

Once you've spent your hours, you pay 10,000 of revenue a year for each extra one.

The four that cut across, each with one line about the firm today:

Position and reputation: You look much like your competitors. / Buyers hear why your clients chose you. / Buyers see your rebrand from next quarter. / Buyers see your rebrand.
Selling: You close nearly every sale. / Your sales lead is learning on named accounts. / Your sales lead closes too.
Delivery capacity: {92%} full. / {95%} full. Two people start next quarter. / {96%} full, with two more people.
Retention: Your biggest client is {30%} of revenue. Account plans: none yet. / Account plans: written in quarter {1}.

You chose: {A bigger firm}.

Heading: Choose this quarter's lever

One lever a quarter. Pull a lever a second time and your team runs more of it, for half your hours. You spend 15 more hours to start a lever that's new this year.

Beside each lever: {30} hours, {20,000} cash (or: no cash), and four squares for the next four quarters.
Key: A quarter it pays in / A quarter you wait / It pays next year

Button in an open lever: Pull {Account growth}

What each lever means at Tarrow & Finch:

Account growth: Your account leads write a plan for each of your ten largest clients and ask for the work those clients give to competitors. You get the first orders this quarter.

Pricing and packaging: You raise prices 4% for every client except the biggest. Each client pays the new price when they renew their contract, and a quarter of them renew each quarter. Your delivery team does no extra work. A few clients will leave over it.

Reactivation: Someone at your firm calls the past clients who went quiet and the buyers whose quotes nobody chased. They run short of names, so a second pull brings you less than the first.

Referrals: You ask your best clients for introductions, and you do the asking yourself. You spend no cash and a lot of your hours.

Partnerships: You sign written terms with a firm that already sells to your buyers. You see nothing for two quarters. After that, their people start conversations for you.

Marketing: You publish, and you pay to put it in front of buyers who don't know you. You get very little back this year. Each time you pull it, you add to the last.

In-person: You take a stand at the trade show and host two dinners. You'll enjoy it. The buyers you meet want to deal with you, so you spend more of your hours here than on most levers.

Direct approach: Your sales lead picks 30 named accounts and opens each conversation with a reason about them. They start slowly, and your sales lead gets better at selling.

New offers: You build a service your clients couldn't buy from you before. Your team builds for two quarters before anyone pays. Your account leads sell it faster when they already have plans.

New markets: You take what works to a region where nobody knows you. You spend more cash and more of your hours than on any other lever, and you see most of the money next year.

Under an open lever, when it applies:

You have {40,000} left, and this lever costs {110,000}.
You pulled this lever in quarter {1}. This time your team runs more of it, so you spend {15} hours and bill the work a quarter sooner. (For Pricing and packaging, Partnerships, Marketing, In-person, New offers and New markets the line ends at "{45} hours.")
This lever is new this year, so you spend 15 of the {55} hours to start it.
You're {40} hours short. You'd take them from running the firm, and you'd lose {400,000} of revenue a year.

## The four events, one a quarter, in an order that changes

A hire and a rebrand both start the quarter after, so neither event comes in quarter four.

Under each: This one is about {retention}, one of the four things that cut across every lever.

Your biggest client wobbles
A competitor has offered them the same work for 10% less. Their new head of purchasing wants a meeting this month.
Account plans: none yet. Their account lead would go without one. / Account plans: your account leads wrote them in quarter {1}. / Account plans: your account leads are writing them this quarter.
Option: Go yourself and offer 3% off (30 of your hours)
Option: Send their account lead with a plan for the account (None of your hours)

Your agency pitches a rebrand
A new name on the vans, a new website and a new sales deck for 150,000, live next quarter. Two buyers told your sales lead last month that your firm looks dated next to its competitors.
You get more from a rebrand when you've pulled the levers that win buyers who don't know you. You've pulled {Marketing and In-person}. / You've pulled none of them yet.
Option: Buy the rebrand (150,000 of your cash)
Option: Say no, and ask ten clients why they chose you (15 of your hours)

Delivery is {92%} full (without JavaScript's figure: Delivery is nearly full)
Your operations lead says the team can't take much more work, and asks you for two more people. They would start next quarter.
Option: Hire two people (60,000 now, and their pay from next quarter)
Option: Hire nobody, and hand back your least profitable work (You give up some revenue)

Three pitches in the same two weeks
You close nearly every sale yourself, and you can be at one of the three. Your sales lead offers to take the other two.
You get more from a second closer when you've pulled the levers that win new buyers. You've pulled {Referrals and Direct approach}. / You've pulled none of them yet.
Option: Give your sales lead two of them, with your notes (None of your hours)
Option: Ask two of the buyers to wait for you (30 of your hours)

When the cash is gone: You don't have it after this quarter's lever.
When the hours are gone: You have {10} left after this quarter's lever, so you'd lose {200,000} of revenue a year for the rest.

## What happened

Heading: What happened in quarter {1}

You pulled {Account growth}. / You pulled {Account growth} again, and your team now runs more of it.

You kept your biggest client, at 3% less. They'll call you first from now on.
Their account lead brought the plan they'd written with the client, and the client stayed at full price.
The client had never seen a plan from your account lead. They moved an eighth of their work to the competitor.
You bought the rebrand. Buyers see it from next quarter.
Buyers now see your rebrand, and more of those who don't know you answer.
Ten clients told you why they chose you, and your people now say it in every proposal.
Two people start next quarter, and you pay them from then.
Your two new people started, so your team can deliver a tenth more work.
You handed back the work that paid least. You lost a little revenue and your team has more time.
Your sales lead won one of the two pitches and learned from the other. You aren't the only one who closes now.
Both buyers waited, and you won both pitches. You're still the only one who closes.
The first quarter of your clients renewed at the higher price, and a few of them left over it.
Your delivery team was full, so you turned work away.
Your delivery team ran above 97% and sent some work out late. A few clients will leave next quarter. (In quarter four: next year.)
You ran out of hours for growth and took them from running the firm. Your team delivered some work late.

Your revenue is running at {19.85 million} a year. It was {19.34 million}. What moved it: (No change: Your revenue is running at {19.2 million} a year, as it was.)

One line for each cause:
{Account growth}, pulled in quarter {1}: {+220,000}.
{Direct approach}, pulled in quarter {2}: nothing yet. First sales next quarter. / First sales in quarter {3}. / First sales next year.
Pricing and packaging, pulled in quarter {2}: nothing yet. The first clients renew next quarter.
The three pitches: {+140,000}.
Clients who left over your price rise: {−40,000}.
Work your biggest client moved to a competitor: {−691,000}.
The 3% you took off for your biggest client: {−173,000}.
Work you handed back: {−202,000}.
Clients who left after late deliveries: {−130,000}.
Work you lost while you took hours from running the firm: {−250,000}.

The last line, by choice:
Your gross profit is running at {7.41 million} a year. It was {7.3 million}. You've added {110,000} this year, and your target is to add 450,000.
You've added {648,000} of revenue a year. Your target is to add 1.5 million. (Below last year: You've lost {120,000} of revenue a year.)
Your biggest client is {29.1%} of revenue. Your target is 27.5% or less. (After they moved work: Your biggest client is {29.1%} of revenue, before I count the work they moved away.)
The average of your three numbers is {28%}. Your target is 40%.

Button: Go to quarter {2} (after quarter 4: See the year)

## The year

Heading: Tarrow & Finch after four quarters

The large figure and its line, by choice:

{+612,000} of gross profit a year, added in four quarters.
{+1.61 million} of revenue a year, added in four quarters.
{27.4%} of your revenue now comes from your biggest client. You started at 30%.
{42%} is the average of your three numbers. You started at 20%.

The verdict: You chose "{A bigger firm}". You did it. / You got part of the way. / This year didn't get you there.
Added when it applies: You hired two people, so the firm did get bigger. / Gross profit fell, and I marked you down for it.

The label for how you played, one of six:
You pulled one lever and saw it through.
You pulled two levers and saw both through.
You saw one lever through and started two more.
You started four things and finished none.
You grew it with your own hands.
You paid for attention and waited.

You pulled {Account growth, then Account growth, then Reactivation, then Referrals}: {three} from Deepen, {one} from Widen, {no} from Transform.
Added when it applies: You never touched the three levers that work with people who already know the firm. / Marketing is one of ten, and this year you waited longest for it. / You spent {30} more hours than you had, and you lost {300,000} of revenue a year for them.

Most owners work one or two of the ten levers, usually the ones they enjoy. The money is often in the others.

Heading: The same year with one lever
You never pulled {Pricing and packaging}. I can replay your year with the same events and your answers, and pull {Pricing and packaging} every quarter. (When you pulled all four plain levers once: You pulled {Account growth} once and moved on.)
Link: Replay my year with only {Pricing and packaging}
After the replay: {+1.38 million} with only {Referrals}
You'd have added {1.38 million} of revenue a year. / Your biggest client would be {27.1%} of revenue. / The average of your three numbers would be {35%}.
You'd have done it. / You'd have got part of the way. / You still wouldn't have got there.
You'd have finished {230,000} ahead of the year you played. / You'd have finished {573,000} behind the year you played, so your own year was the better one. / You'd have finished where you did.
You'd have spent {140} of your hours. You spent {130}.

Heading: The revenue bridge
Last year: 19.2 million
{Account growth}, quarters {1 and 2}: {+900,000} this year, {+36,000} on its way
{Referrals}, quarter {4}: +0 this year, {+627,000} on its way
The three pitches: {+140,000}
One row for each cause of lost revenue, in the words of the quarter's recap.
This year, at the pace of quarter four: {20.81 million}
Still on its way by the middle of next year: {+702,000}
Key: Revenue you added / Revenue that left / On its way, not yours yet / One square is 50,000 a year

Heading: Gross profit
{7.3 million} to {7.73 million} a year
You spent {110,000} of the 500,000 in cash and {160} of your 260 hours. You also hired two people.

Heading: How much the firm depends on you
Someone other than you starts the conversation: {20%} to {25%}
Someone other than you closes: {15%} to {35%}
Your largest clients call someone else first: {25%} to {65%} (no change: {25%}, as before)
Key: Someone else in the firm / You / One stroke is 5%

Heading: Your biggest client
30% of revenue to {28.3%}
Key: Revenue from your biggest client / The other clients / One square is 1% of revenue

Button: Challenge another owner
They get the same firm, your choice and your four events. I show them your levers when they finish.
Links: Save my result as an image / Copy my result / Play again
After a copy: Copied. Paste it wherever you like. / Copied, with a link to the same year. Paste it into a message to another owner.
After the image: Saved as pull-one-lever.png. You'll see your result on it and none of your levers. (If the browser can't: Your browser couldn't draw the image. Copy your result instead.)

The message: I added {1.61 million of revenue a year} in Pull one lever. You get the same firm, the same choice and the same four events. Can you beat it?

The image: Pull one lever. A four-quarter growth game. The large figure and its line, the verdict, the label, ten tally strokes, and three lines: Sales and client calls without the owner: {42%} / Biggest client: {28.3%} of revenue / {160} of 260 owner hours spent. Last line: Same firm, same year: muscatazzopardi.com/tools/pull-one-lever

The copied result starts: Pull one lever: my year at Tarrow & Finch

## From another owner's challenge

Heading above the firm: Another owner challenges you
They chose "{A bigger firm}" and {added 1.61 million of revenue a year}. You get the same firm, the same choice and the same four events in the same order. I'll show you their levers when you finish.

On the year's page, when you finish:
Heading: You and the owner who challenged you
You beat them by {346,000 a year}. / They beat you by {1.2 points}. / You finished level with them.
Columns: You / They. Rows: Revenue added (or Gross profit added, Biggest client, Three numbers) / Verdict (Did it, Part of the way, Didn't get there) / Quarter 1 to Quarter 4 / Hours spent / Cash spent
Button: Challenge them back

## From another owner's result

Heading: A year at Tarrow & Finch
Another owner sent you their year at Tarrow & Finch, a made-up firm.
The verdict and the lines under it say "They" in place of "You".
Button: Play it yourself

## Without JavaScript

You need JavaScript switched on to play. It's a short game: you run a made-up B2B firm for four quarters, pull one of the ten growth levers each quarter and see what your choices do to revenue, gross profit and how much the firm depends on you.

My [other tools](/tools) come with a sum you can do on paper, and you can read [the ten levers](/growth-levers) without JavaScript.

## What these numbers can't see

I made up every number. Tarrow & Finch has one gross margin, 24 tidy clients and a year that goes the way I wrote it. Your firm is messier than that, and I can't tell you from a game which lever you should pull first. I don't choose levers this way with a client.

In a Growth Levers Audit I read your own numbers with your finance lead, interview your people, and you and I choose the lever together.

Link: See how the audit works → /work-with-me
Second link: Read the ten levers → /growth-levers
Third link: More tools → /tools
