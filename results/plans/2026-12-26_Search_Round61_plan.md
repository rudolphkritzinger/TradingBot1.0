# Plan, search round 61: the Bitcoin bot's signals, traded with options

26 December 2026, written before any result. 4 versions, each with 2 neighbours.

**In plain words:** when your bot thinks Bitcoin will rise, it buys Bitcoin and sets a stop. Here we buy a ticket instead: it gains when Bitcoin rises, and can never lose more than its price. When the bot closes its trade, we sell the ticket. For a fall we buy the opposite ticket.

**Why it could help.** The bot loses two trades in three and lives off a few big moves. A ticket fits that: small fixed losses, growing gains. And it can't be thrown out by a jump over the stop. Against it: tickets on Bitcoin are dear, and lose value every day.

**Starting point:** something that works (the demo bot's rules, unchanged), with an earner new to it (options). Round 17 bought options on fixed days without any signal, and was dropped.

**Rules.**
- The bot's own 427 trades, replayed by the minute and compared with its file.
- The option is chosen when the bot acts: ending in about 30 days (20 to 60), real traded price of the next hours (12 at most).
- **near:** starts a quarter of a usual swing away from the price (0 and a half as neighbours). **far:** a full swing away (0.75 and 1.25), cheaper but needs a big move.
- Every ticket costs the same share of the account. Sold in the hour after the bot closes its trade.
- Four versions: near alone, far alone, and each of them half and half with the bot.

**Costs:** the exchange's fee (0.03% of Bitcoin's price, at most 12.5% of the ticket) and 5% of the ticket's price for the gap between buyers and sellers, each way. Doubled in the double test.

**Old prices:** March 2018 to March 2020 and April 2020 to 2021. In both, at the same 20% worst drop: at least 1.1 times the bot's growth, ahead of the bot at double costs for both, both neighbours ahead of the bot, and ahead in 80% of reshuffled histories. The best one is locked.

**One check on 2022 to 2025** with the same four lines, only if something is locked. Those option prices aren't even downloaded yet. Any miss means Drop.

**Traps, written down first**
- The bot's trades of all these years were seen before. The option prices at its trades were not.
- Where a chosen option has no trade in the next hours, the price is worked out from others of the same trade.
- Options on Bitcoin need another platform (Deribit), and it isn't checked if a South African can use it.
- 2026 stays closed.

Run: `python backtests/ticket_round61.py --fetch --span old`, then `--search`
