---
page: site
title: Global text (nav, footer, newsletter, contact form, 404, default meta)
# EDIT-THEN-SYNC. These strings appear across the whole site (not on one page),
# so they don't have a page file of their own. Edit any value here, tell Claude,
# and it gets synced into the right component. Keep the "Label:" prefixes; they
# tell Claude which string is which. Change only the text after the colon.
---

## Header (every page)

Mark: R/M/A

## Nav (every page, in this order)

Nav 1: Home
Nav 2: Work with me
Nav 3: Growth Levers
Nav 4: Tools
Nav 5: Writing
Nav 6: About
Nav 7: Contact

## Footer (every page)

Byline: Richard Muscat Azzopardi
Title: Fractional Chief Growth Officer
Link 1 label: Work with me
Link 2 label: Contact
Link 3 label: Now
Link 4 label: Resources
Link 5 label: Tools
Link 6 label: LinkedIn

## Newsletter (in the footer of every page)

Heading: New essays by email.
Line under the heading: I send one when I've written something worth your time.
Email placeholder: you@example.com
Button: Subscribe
Success message: Done. You'll hear from me when there's something worth reading.
Not-yet-wired message: The signup isn't wired up yet. Try again in a day or two.
Error message: Something went wrong. Try again in a moment.
Waiting message (while the bot check finishes): One moment…
Bot check failed: That didn't go through. Refresh the page and try again.
Bot check blocked (shared with the contact form): This form uses a quick Cloudflare check that didn't load. If you block scripts from challenges.cloudflare.com, allow it and try again.
No-JavaScript page: The signup needs JavaScript switched on. Switch it on and try again, or find me on LinkedIn.

## Contact form (on the Contact page)

Name label: Name
Email label: Email
Message label: Message
Button: Send
Sending message: Sending…
Success message: Thanks. That's on its way to me.
Missing-fields message: Please fill in your name, email and message.
Not-yet-wired message: The contact form isn't wired up yet. Please reach out on LinkedIn instead.
Error message: Something went wrong. Please try again or reach out on LinkedIn.
Bot check failed: That didn't go through. Refresh the page and try again.
No-JavaScript page: This form needs JavaScript switched on. Switch it on and try again, or find me on LinkedIn.

## 404 page (shown for a broken link)

Heading: Nothing here.
Body: The page you were after has moved, or never existed. Start again from [the home page](/).

## Default meta (used by any page without its own)

Default browser title: Richard Muscat Azzopardi, Fractional Chief Growth Officer
Default meta description: Marketing is only one of ten ways to grow a B2B firm. Richard Muscat Azzopardi, Fractional Chief Growth Officer, audits all ten with owners and writes the plan for building growth.
Writing index title: Writing | Richard Muscat Azzopardi
Writing index description: Essays by Richard Muscat Azzopardi on growth, commoditization and running a business with kindness.
Resources index title: Resources | Richard Muscat Azzopardi
Resources index description: Research I've run and playbooks you can use on your own firm. Every finding says when I ran it, what I counted and how you can check it.
Resources index line under the title: the same sentence as its description.
Resources index groups: Research (first), Playbooks (second). Each research entry shows its collection date and sample. The old /playbooks addresses redirect to /resources (public/_redirects).

## Notes

- Ask Claude before you rename a nav word. Each one is also the name of a route.
- Each page's browser title and search description are at the top of that page's own file in this folder.

## End of an essay, playbook or research page (on yellow, after the text)

Invitation (the closing sentence of About, reused): If any of that sounds like the start of a conversation, [I'd like to hear from you](/contact).
Line above the next piece: Read this one next.
Link under an essay: More essays
Link under a playbook or a research page: More resources

## The tool under an essay's byline (one link, before the text)

For the essay on clients' spend: Count it for your own clients: [Money on the table](/tools/money-on-the-table)
For an essay on being chosen on price: See what you give up when you discount: [Price rise and discount](/tools/price-rise-and-discount)
For the feast-and-famine essay: Count the three numbers for your own firm: [How much does the firm depend on you?](/tools/owner-dependence)
For any other essay: Do the sums for your own firm: [Five tools for owners](/tools)
Also written, for essays to come: Check it for your own firm: [How much rides on your biggest clients?](/tools/client-concentration) and Estimate it for your own firm: [What's in the quotes nobody chased?](/tools/quotes-gone-quiet)
