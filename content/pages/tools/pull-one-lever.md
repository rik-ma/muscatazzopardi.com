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

After each choice's own line:

Earn more without getting bigger: I'll judge you on the gross profit you add with nobody hired.
A bigger firm: I'll judge you on the revenue you add.
A safer firm: I'll judge you on how far your other clients outgrow the biggest one.
A firm that runs without me: I'll judge you on three numbers: who starts the conversation, who closes, and who your clients call first.

Button: Start the year

## A quarter

Heading: Quarter {1} of 4

Figures: Revenue, a year at this pace / Gross profit, a year at this pace / Your hours left / Cash left

The four that cut across, each with one line about the firm today:

Position and reputation: You look much like your competitors. / You've started on it. / Buyers hear why your clients chose you.
Selling: You close nearly every sale. / Your sales lead is learning on named accounts. / Your sales lead closes too.
Delivery capacity: {92%} full. / {96%} full, with two more people.
Retention: Your biggest client is {30%} of revenue.

You chose: {A bigger firm}.

Heading: Choose this quarter's lever

One lever a quarter. Open a lever to read what it means at Tarrow & Finch.

Beside each lever: {30} hours, {20,000} cash (or: no cash), and four squares for the next four quarters.
Key: A quarter it pays in / A quarter you wait / It pays next year

Button in an open lever: Pull {Account growth}

What each lever means at Tarrow & Finch:

Account growth: Your account leads write a plan for each of your ten largest clients and ask for the work those clients give to competitors. You get the first orders this quarter.

Pricing and packaging: You raise prices 3% for every client except the biggest, and give them a quarter's notice. Your delivery team does no extra work. A few clients will leave over it.

Reactivation: Someone at your firm calls the past clients who went quiet and the buyers whose quotes nobody chased. They run out of names, so a second pull brings you half as much.

Referrals: You ask your best clients for introductions, and you do the asking yourself. You spend no cash and a lot of your hours.

Partnerships: You sign written terms with a firm that already sells to your buyers. You see nothing for two quarters. After that, their people start conversations for you.

Marketing: You publish, and you pay to put it in front of buyers who don't know you. You get very little back this year. Each time you pull it, you add to the last.

In-person: You take a stand at the trade show and host two dinners. You'll enjoy it. The buyers you meet want to deal with you, so you spend 90 of your hours on it.

Direct approach: Your sales lead picks 30 named accounts and opens each conversation with a reason about them. They start slowly, and your sales lead gets better at selling.

New offers: You build a service your clients couldn't buy from you before. Your team builds for two quarters before anyone pays. Your account leads sell it faster when they already have plans.

New markets: You take what works to a region where nobody knows you. You spend more cash and more of your hours than on any other lever, and you see most of the money next year.

Under an open lever, when it applies:

You have {40,000} left, and this lever costs {110,000}.
You're {40} hours short. You'd take them from running the firm, and your team would deliver some work late.
You pulled this lever in quarter {1}. You'll get less from it this time. (Marketing: This time you add to it.)

## The four events, one a quarter, in an order that changes

Under each: This one is about {retention}, one of the four things that cut across every lever.

Your biggest client wobbles
A competitor has offered them the same work for 10% less. Their new head of purchasing wants a meeting this month.
Option: Go yourself and offer 3% off (30 of your hours)
Option: Send their account lead with a plan for the account (None of your hours)

Your agency pitches a rebrand
A new logo, a new website and a new sales deck for 180,000. They say your firm looks dated next to its competitors.
Option: Buy the rebrand (180,000 of your cash)
Option: Say no, and ask ten clients why they chose you (15 of your hours)

Delivery is {92%} full (without JavaScript's figure: Delivery is nearly full)
Your operations lead says the team can't take much more work, and asks you for two more people.
Option: Hire two people (60,000 now, and their pay every quarter)
Option: Hire nobody, and hand back your least profitable work (You give up some revenue)

Three pitches in the same two weeks
You close nearly every sale yourself, and you can be at one of the three. Your sales lead offers to take the other two.
Option: Give your sales lead two of them, with your notes (None of your hours)
Option: Ask two of the buyers to wait for you (30 of your hours)

When the cash is gone: You don't have it after this quarter's lever.

## What happened

Heading: What happened in quarter {1}

You pulled {Account growth}. You billed the first work from it this quarter. / You've billed nothing from it yet. / Your clients have a quarter's notice.

You kept your biggest client, at 3% less. They'll call you first from now on.
Their account lead brought the plan they'd already written with the client, and the client stayed at full price.
The client had never seen a plan from your account lead. They moved an eighth of their work to the competitor.
You bought the rebrand. Buyers will see it in two quarters.
Ten clients told you why they chose you. From next quarter your people say it in every proposal.
Two people start next quarter, and you pay them from today.
You handed back the work that paid least. You lost a little revenue and your team has more time.
Your sales lead won one of the two pitches and learned from the other. From next quarter you aren't the only one who closes.
Both buyers waited for you. You're still the only one who closes.
Your clients now pay the higher price, and a few of them left over it.
Your delivery team was full, so you turned work away.
Your delivery team ran above 97% and sent some work out late. A few clients will leave next quarter.
You ran out of hours for growth and took them from running the firm. Your team delivered some work late.

Your gross profit is running at {7.41 million} a year. It was {7.3 million}. (No change: Your gross profit is running at {7.3 million} a year, as it was.)

Button: Go to quarter {2} (after quarter 4: See the year)

## The year

Heading: Tarrow & Finch after four quarters

The large figure and its line, by choice:

{+612,000} of gross profit a year, added in four quarters.
{+1.24 million} of revenue a year, added in four quarters.
{27.4%} of your revenue now comes from your biggest client. You started at 30%.
{42%} is the average of your three numbers. You started at 20%.

The verdict: You chose "{A bigger firm}". You did it. / You got part of the way. / This year didn't get you there.
Added when it applies: You hired two people, so the firm did get bigger. / Gross profit fell, and I marked you down for it.

You pulled {Account growth, then Pricing and packaging, then Reactivation, then Direct approach}: {three} from Deepen, {one} from Widen, {no} from Transform.
Added when it applies: You never touched the three levers that work with people who already know the firm. / Marketing is one of ten, and this year you waited longest for it. / You spent {30} more hours than you had, and your delivery team paid for them.

Most owners work one or two of the ten levers, usually the ones they enjoy. The money is often in the others.

Heading: The revenue bridge
Last year: 19.2 million
{Account growth}: {+480,000}, one row of squares for each lever
Clients who left or bought less: {−230,000}
This year, at the pace of quarter four: {20.1 million}
Still on its way from levers you pulled late: {+600,000}
Key: Revenue you added / Revenue that left / On its way, not yours yet / One square is 50,000 a year

Heading: Gross profit
{7.3 million} to {7.91 million} a year
You spent {310,000} of the 500,000 in cash and {215} of your 260 hours. You also hired two people.

Heading: How much the firm depends on you
Someone other than you starts the conversation: {20%} to {45%}
Someone other than you closes: {15%} to {35%}
Your largest clients call someone else first: {25%} to {35%} (no change: {25%}, as before)
Key: Someone else in the firm / You

Heading: Your biggest client
30% of revenue to {27.4%}
Key: A twentieth of revenue from your biggest client / The other clients

Button: Challenge another owner
Links: Copy my result / Play again
After a copy: Copied. Paste it wherever you like. / Copied, with a link to your result. Paste it into a message to another owner.

The message: I ran Tarrow & Finch, a made-up B2B firm, for four quarters with one growth lever a quarter. I chose "{A bigger firm}" and {added 1.24 million of revenue a year}. Can you beat it?

## From another owner's link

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
