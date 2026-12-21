# Food Delivery – notes for automation

Captured 2026-10-11 on device 1080x2400 (reference in
src/auto_eatventure/coords/reference.py is 1220x2712, so convert:
ref = device * 1220/1080 ≈ * 1.1296).
All coordinates below are DEVICE pixels (1080x2400).

Purpose (from user): mainly to complete a quest. Activate Food
Delivery whenever possible.

The screenshots referenced here are kept only locally (not committed,
~10 MB), same as in `experiments/popular_dish/`.

## Flow (verified manually)

1. Main screen: second white button top-left (below the person
   button) with a delivery truck at ~(66, 570). Usually there, but it
   can move (see "Truck button states"); the icon shows the state
   (`fd_01_available.png` = available).
2. Tap truck -> dialog **"Food Delivery"**, section "New Orders"
   (`fd_02_after_truck_tap.png`), 3 order rows (customer, food icon
   with count, coin reward). Each row has buttons:
   - Reject ~(312, y), Accept ~(540, y), video x2 ~(768, y)
   - row y: 1032, 1462, 1890
   - one row may have a "Best Deal" badge
   - Red X close at ~(900, 534)
3. Decision (user): always take the FIRST order -> tap its Accept
   ~(540, 1032).
4. After Accept the dialog closes by itself, back on main screen
   (`fd_03_after_accept_first.png`). The truck button now shows a
   green progress counter **"0/21"** under the truck (~(72, 614))
   = delivery running, 21 items of the ordered food to produce.
5. When the delivery is done, a ~3 min cooldown starts
   (`fd_04_cooldown.png`): truck is GREY/faded and a grey countdown
   ("1m 47s") is shown under it. Then it becomes available again
   (black truck, no text under it).

## Truck button states

- available: black truck, nothing under it -> tap it
  (`fd_05_available_excl_*.png`: with a pulsing red "!" badge in the
  top-right corner of the button, small/big size alternates)
- running:   black truck + green "N/M" counter under it
- cooldown:  grey truck + grey "Xm Ys" countdown under it
- unavailable: grey truck, nothing under it (seen in the Popular Dish
  screenshots, e.g. right after renovation; reason unknown)

Position is NOT fixed: usually button center ~(66, 570), but when
the person button above is missing the truck button moves up to
~(66, 390) (seen only in Popular Dish era screenshots with the truck
grey, never in the available state - not verified for tapping).
=> search in a left column ROI (x 0..200, y 250..850) and tap the
found position.

Not verified yet: a first order with a "Best Deal" badge. If the
badge shifts the Accept button out of its ROI, the bot just closes
the dialog and tries again after the 60 s pause.

## Detection analysis (template = truck lower half + empty text area,
## device crop [540:630, 8:128] of fd_05_available_excl_1.png)

- The "!" badge never reaches y >= 540, so it doesn't affect it.
- TM_CCOEFF_NORMED (HSV or BGR) can NOT tell black from grey truck
  (it is invariant to brightness): grey/unavailable scores 0.988.
- TM_SQDIFF_NORMED on BGR (lower = better):
  available 0.000 (all 8 badge frames), running 0.049, unavailable
  grey 0.092, cooldown 0.116, dimmed under a dialog >= 0.62.
  => threshold ~0.02 separates "available" from everything else.

## Implementation (branch foodDelivery)

- `FOOD_DELIVERY_ENABLED="1"` in `.env`, off by default.
- Every loop screenshot: `food_delivery.find_truck()`
  (SQDIFF, ~15 ms) -> `food_delivery.accept()`: tap truck, verify the
  first order's Accept button (HSV template, ROI), tap Accept, verify
  the dialog closed. After any attempt the checks pause for 60 s
  (code review: a falsely confirmed accept must not loop). Success logged to autoplay.log only (user: key_events.log
  would get cluttered).
- Templates: `food_delivery_available.png` (from
  `fd_05_available_excl_1.png` [540:630, 8:128]),
  `food_delivery_accept.png` (from `fd_02_after_truck_tap.png`
  [994:1080, 444:636]), both upscaled to reference resolution.
- What happens to a running delivery on renovation / fly is not
  investigated (user: doesn't matter much and it is rare).

## Observed in the bot run (2026-10-11)

- Accepted 11:39:49, renovation clicked ~11:40:57, at ~11:41:30 the
  truck showed cooldown "1m 51s" (`fd_06_after_renovation.png`), so the
  cooldown started ~11:40:20 = the delivery had already finished
  ~30 s after Accept, before the renovation. => Renovation does NOT
  reset the delivery cooldown.
- Second renovation 11:50:54, cooldown started ~11:50:29: again the
  delivery (accepted 11:50:02) finished ~30 s after Accept. Deliveries
  are short, so a renovation rarely hits a running one.

## Receipts: "Order completed!" Claim (2026-12-13)

Since 2026-12-09 ~23:00 one phone (Xiaomi, Eatventure 1.56.0) has
another dialog: title "Delivery", a receipt counter top-left and the
tabs Delivery / Upgrades at the bottom; the other phone (same game
version) still has the old one. The bot accepted nothing there for
four days (~700 "Food Delivery dialog not found" a day): a finished
delivery leaves a card "Order completed!" with the receipt count and
a blue **Claim** button over the first order, and the Accept of the
first order is not there until Claim is tapped.

Screenshots (local only, 1080x2400): `fd_08_order_completed.png`,
`fd_09_after_claim.png`, `fd_10_upgrades_first_free.png`,
`fd_11_upgrades_one_unlocked.png`, `fd_12_cash_magnet.png`,
`fd_13_info.png`, `fd_14_truck_states.png`.

- Claim at ~(540, 1422): the counter goes up by 1, the card is gone
  within 1 s and the three orders show (first Accept at ~(540, 950));
  the dialog stays open.
- One order by hand, 23:29:21 Accept (dialog closes by itself):
  "0/22" ... "16/22" 23:29:30, done before 23:29:33 (12 s). Then the
  truck is grey with the countdown from 3 min and a red "!" badge,
  from 23:32:31 black with the badge and nothing under it = looks
  available; the dialog opened then shows "Order completed!".
  So Claim comes once per order, at the next opening.
- Info screen (the "i" beside the title): Accept an order -> Finish
  the delivery -> Get receipts -> Upgrade deliveries with receipts.
- Upgrades tab: 9 hidden cards ("?"). The first Unlock was Free
  (taken by hand: "Cash Magnet" Level 1, delivery orders give 3 % more
  cash; upgrade to 6 % for 7 receipts), the next Unlock costs 5
  receipts. A red "!" on the tab / truck = something to claim or buy.
  The Upgrades tab does not open while "Order completed!" is shown.

Implementation: `food_delivery._claim_receipt()` in `accept()`, after
the dialog opens: Claim found (template `food_delivery_claim` from
`fd_08` [1378:1468, 425:655], HSV, 0.9, area
`food_delivery_claim_roi`) -> tap, 1.5 s, new screenshot, then Accept
as before. Scores: 0.961 on the card, <= 0.74 elsewhere (0.53 on the
Upgrades tab, 0.74 on "Use Cloud" of the cloud save dialog, outside
the area). Receipts are not spent by the bot.

First night with the Claim (2026-12-13 23:36 - 2026-12-14 03:30):
61 receipts claimed, 62 orders accepted. Twice (01:13, 03:01) no
Accept was in the area right after Claim (score 0.31) nor at the next
opening a minute later (no Claim then either); the third opening
accepted an order. What the dialog showed then is not known (no
screenshot); the bot closes it by its X and tries again after 60 s.
Explained 2026-12-21: a VIP order was on top, see below.

## Receipt and level changes (2026-12-14)

203 orders accepted by the bot from 2026-12-13 23:36 to 2026-12-14
12:37 (Xiaomi), 200 receipts claimed at the next opening:

- Renovation between Accept and the next opening: 81 of 81 claimed
  (the shortest 22 s after Accept).
- Flight to the next city: 15 of 17 claimed, in the new city. The two
  lost ones had the Fly tap 6 s and 23 s after Accept (the dialog in
  the new city had no "Order completed!", the first order's Accept at
  once); kept ones from 30 s. So a flight ends a running order
  without a receipt, a finished one keeps it.
- One order without any level change had no Claim at the next opening
  either (12:33, cooldown seen after it; a screenshot took 88 s then).
  Not explained.

Decision (user, 2026-12-14): 3 lost of 203 is not worth more code.
A wait before the flight (sleep until 60 s after the last Accept; 5
of the 17 flights came within 60 s of one) was written and taken out
again the same day.

## VIP order on top (2026-12-21)

The user saw the bot not taking an order. Screenshot (local only):
`fd_15_vip_order.png`. The first order is sometimes a **VIP** one
(pink card, reward in gems, e.g. 14): it has only Reject and an
Accept with the ad icon, at ~(679, 956) on 1080x2400; the plain
Accept of the other orders is at x ~541 (y 956 / 1385 / 1814). The
old area held only the first order's plain Accept, so the bot closed
the dialog and tried again each minute until the VIP order was gone
(2 - 3 min; 8 of 129 attempts on 2026-12-21, 13 - 22 a day before).

Fix: `_find_accept()` looks in the areas of all three orders
(`food_delivery_accept_rois`) and takes the first plain Accept. The
ad Accept is never tapped: its center is 138 px right of the plain
one, outside the areas (centers x 506 - 574 fit), and it scores 0.87
< 0.9 even when searched on the whole screen.

Verified live (Xiaomi) 14:44:45: Claim, first area 0.312, second
0.963 -> tapped, dialog closed; the next opening 14:47:47 had "Order
completed!" (receipt claimed) and a plain first order again.
