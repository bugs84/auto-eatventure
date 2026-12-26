# Game Loop

> <- Back to [AGENTS.md](../../AGENTS.md)

## Overview

The main game loop is `GameLoop` in `src/auto_eatventure/game_loop.py`
(module paths below are relative to `src/auto_eatventure/`). `run()`
calls `play_once()` **indefinitely**; each call takes one screenshot
and works through the steps below, calling functions of the `actions/`
modules (some steps end the loop early). The loop itself is pure
orchestration.

`run()` in `main.py` prepares it: logging, connection to the phone,
`ScaledCoords` and scaled templates, `Device.start_app()`, the start
dialogs and the null spot (below), then `GameLoop(game).run()`.

## Cloud save (on request)

When the account was played on another phone, the game offers that
progress at its next start ("Cloud Save found!": Use Local / Use
Cloud). The bot loads it when the file `use_cloud_save` (empty, in the
project root) exists at its start - `cloud_save.load()`, called by
`run()` before everything else:

1. The game is force-stopped and started (the dialog comes only after
   a start of the game).
2. Up to `DIALOG_TIMEOUT_S` (10 min; the dialog came 4 s to 7 min
   after the first start dialog was closed) the screenshot is checked
   every 3 s for the dialog's title. Until then Offline Earnings and
   dialogs with a red X ("While you were away...") are closed; the
   title is looked for first, so no X is tapped on the dialog itself.
3. "Use Cloud" is tapped where its template matches, never blindly.
   Without the button (an older game than the one that saved shows
   "Update your game to load this progress!") the bot logs an ERROR
   key event and ends; the request file stays, so every start tries
   again and the local progress is not played meanwhile.
4. "Restart required!" follows: "Close Game" is tapped (blindly after
   20 s, when the title is gone), the game force-stopped, the request
   file deleted and the start goes on as usual (`start_app()`,
   `wait_until_ready()`). Key event `CLOUD SAVE - Loaded, game
   restarted`.

Without the dialog in time (nothing newer in the cloud) the request
file is deleted too and the bot plays the local progress (`WARNING -
No cloud save offered`). Without the file a "Cloud Save found!" dialog
is not handled: the bot must not run on a phone while the account is
played on another one. Notes: `experiments/cloud_save/NOTES.md`.

## Startup (`wait_until_ready`)

Before the loop, `start_dialogs.wait_until_ready()` polls every 5 s
until the settings icon is visible or the offline earnings dialog is
closed.
If the bot is restarted while a dialog covers the screen, it taps the
known ones and keeps waiting: the "Welcome to <city>" "Okay" button
(after a flight) and the first stand's "Open" button (after a
renovation), via the same helpers as the level transition.
"Restaurant Race ended!" (no X) gets its Claim tapped
(`race_reward.claim()`, gems, no ad; only when the Claim button is
bright, i.e. not covered by another dialog). Any other dialog with a
red X is closed by it (`popups.close_popup()`),
e.g. "While you were away..." (helper invite gems, its Claim buttons
are never tapped) or Offline Earnings on phones where its template
doesn't match (its "Collect x2" plays an ad and is never tapped).
Every wait logs `Init: waiting for game to be ready`, so an unknown
dialog shows up in the log instead of a silent hang.

These start dialogs come when the server answers, up to ~30 s after
the game is ready, and not on every start. The bot doesn't wait for
them: during the first `LATE_DIALOGS_WATCH_S` (60 s) of the game
loop, every `LATE_DIALOGS_CHECK_S` (15 s) the loop screenshot is
checked (`LateDialogWatch.close_dialogs()` in
`actions/start_dialogs.py`), and a dialog that dims it is closed like
in step 1 of the null spot below (`close_dimming_dialogs()`); that loop
then ends. Screenshots:
`experiments/start_dialogs/NOTES.md`.

## Null spot (ad protection)

`game.null_spot` is the spot tapped to close station popups. It
must be on the restaurant (the top bar catches taps there, so the
popup stays open) but must not hit a customer bubble: on Xiaomi the
spot at y=340 (301 there) hit the investor's bubble, its "Investor"
dialog opened and its blue **Claim** button (~(540, 1548), where the bot taps
stations) started an ad the bot could not leave for hours.

The spot can't be derived from the resolution, the status bar height
differs between phones. The top bar ends with a black line across
the screen (Xiaomi 1080x2400: y=226, OnePlus Nord 3 1240x2772:
y=284), so `null_spot.place_below_top_bar()` (`actions/null_spot.py`,
line search in `vision/top_bar.py`) finds it once at start, right after
`wait_until_ready()`:

1. **Close dialogs.** On a dimmed screen the line comes out wrong, so
   a fresh screenshot is checked first
   (`start_dialogs.close_dimming_dialogs()`): a dialog dims the white
   settings gear (`popups.is_screen_dimmed()`: max brightness <
   `SETTINGS_GEAR_MIN_BRIGHTNESS`, 200, in `settings_roi`; station
   popups don't dim it). A dimming dialog is closed by its "Okay"
   (Welcome to <city>), "Open" (first stand), the race reward's Claim
   or red X, else by a tap outside it on the fallback spot (Back
   doesn't close dialogs). Then 1 s wait and a new check, at most
   `DIMMING_DIALOG_CLOSE_TRIES` (5) times.
2. **Find the line.** Rows with over 90 % black pixels (every channel
   < 10) in the band 6-15 % of the screen height (ads and loading
   screens have black rows higher up). The line is the **end of the
   first run** of black rows, so a black row lower in the restaurant
   (e.g. a night city) can't move the spot down; a run reaching the
   band bottom is no line. Runs shorter than
   `top_bar_line_min_rows_y` (5 reference px) are gaps between HUD
   elements and are skipped (the Xiaomi line has 13 rows).
3. **Place the spot** `null_spot_below_top_bar_y` (22 reference px)
   below the line: still on the restaurant, above the tables. Xiaomi:
   y=245, OnePlus: y=306. x stays from `coords/reference.py`. Logged as
   `Null spot below the top bar (y=226): (784, 245)`.
4. **Fallback.** If the screen stays dimmed or no line is found, the
   spot stays at `null_spot_fallback` from `coords/reference.py` (y=278) and an
   ERROR goes to `autoplay.log` and `key_events.log` with the reason,
   the risk and the fix (check a screenshot of the phone, adjust
   `actions/null_spot.py`).

Nothing of this runs in the game loop.

## Loop Structure

`GameLoop.play_once()` (simplified):

```python
self.loops += 1
if self.stale.check(game):                      # StaleWatch
  self._game_restarted(); return                # the game was stuck
self._select_popular_dish()                     # when its Timer is due
self._collect_adventures()                      # after start, every 5 h
game.screen.capture()
if self.late_dialogs.close_dialogs(game):       # first 60 s, every 15 s
  return
if self._leave_other_event():                   # inside e.g. Moon
  return
if self._play_potion_shop():                    # every 30 min, if running
  return
if self._accept_food_delivery():                # truck available
  return
if helper_invite.is_available(game):            # helper available
  self._invite_helper()
  return
if self.loops % POPUP_CHECK_LOOPS == 0:         # every 150 loops
  popups.close_popup(game)
upgrades.buy_if_available(game)                 # upgrade badge shown
if self.loops == 1 or self.loops % BOX_CHECK_LOOPS == 0:
  boxes.open_all(game)                          # first and every 2nd loop
icons = stations.find_icons(game)
if icons:
  self._upgrade_stations(icons)   # reposition once / scroll / upgrade
else:
  self._no_station_to_upgrade()   # stale count, next level check
```

The optional steps run only when switched on in `config.py` and
their `Timer` (`timer.py`) is due.

## Periodic Actions

| Condition | Action | Function |
|-----------|--------|----------|
| Every loop | Capture screenshot | `game.screen.capture()` |
| First loop, then `loops % BOX_CHECK_LOOPS == 0` (2) | Find and open boxes | `boxes.open_all()` |
| Upgrade button shows its red badge | Open upgrade menu, buy affordable upgrades | `upgrades.buy_if_available()` |
| `loops % NEXT_LEVEL_CHECK_LOOPS == 0` (10), no station icon | Check next level / city | `levels.go_to_next_level()` |
| `loops % POPUP_CHECK_LOOPS == 0` (150) | Close accidental popups | `popups.close_popup()` |
| First 60 s, every 15 s | Close late start dialogs (dimmed screen) | `LateDialogWatch.close_dialogs()` |
| `FOOD_DELIVERY_ENABLED` and truck available | Accept a Food Delivery order (the first without an ad) | `food_delivery.find_truck()`, `accept()` |
| `HELPER_INVITE_ENABLED` and helper available | Invite the first helper | `helper_invite.is_available()`, `invite()` |
| `COLLECT_ADVENTURES_ENABLED` and its timer due (first loop, then every 5 h) | Collect the free Adventures rewards | `adventures.collect()` |
| `POPULAR_DISH_ENABLED` and its timer due | Select first dish as Popular Dish, Start + Stop at once | `popular_dish.select()` |
| Inside an event the bot does not play (green event coin; e.g. Moon, entered by mistake on 2026-11-25 when it started during a renovation) | Leave it: the event's button (found by its green countdown), then Exit | `events.is_inside()`, `leave()` |
| `POTION_SHOP_ENABLED` and its timer due (first loop, then every 30 min) | Enter the Potion Shop event and play it until it ends | `PotionShopWatch.play_if_due()` |

### Popular Dish (Masterchef quest farming, optional)

Disabled by default; enable with `POPULAR_DISH_ENABLED="1"` in `.env`.
It is only useful for the Masterchef quest that counts Popular Dish
selections - the skill effect is not used, so the bot selects the
first dish, starts the skill and stops it right away. Flow: skill
circle (top center) -> Active Skills -> Select -> first dish tile ->
Start -> Stop -> close dialogs with `popups.close_popup()`.
Every tap is verified by the Select/Start/Stop templates.

- Success: next try after `popular_dish.COOLDOWN_S` (10.5 min cooldown)
- Failure (cooldown, no stand open yet): retry after
  `popular_dish.RETRY_S` (60 s)
- Renovation / new city resets the game cooldown, but no dish can be
  selected before the first stand is open, so the next try waits for
  the first station upgrade (`popular_dish_waits_for_upgrade`), then
  runs right away
- The dish grid is centered with max 3 tiles per row, so the first
  tile's x depends on the dish count; all positions are tried in order

### Food Delivery (quest farming, optional)

Disabled by default; enable with `FOOD_DELIVERY_ENABLED="1"` in `.env`.
The screenshot of every loop iteration is checked (~15 ms) for an
available delivery truck button in the left button column
(`food_delivery.find_truck()`). If found,
`food_delivery.accept()` taps it, verifies the "Food Delivery" dialog
by an order's Accept button (its height differs between dialog
layouts) and taps it where found: the first of the three orders that
has a plain Accept. A VIP order (gems as the reward) has only an
Accept for an ad, beside the place of the plain one; it is passed
over and the next order is taken. The dialog closes
by itself and the delivery completes without any further tap. The
loop then ends (`return`), so its other steps are skipped.

In the dialog with the receipt counter (title "Delivery", tabs
Delivery / Upgrades; on one phone since 2026-12-09) a finished
delivery leaves "Order completed!" with a **Claim** button over the
first order. The truck looks available then too, so the same
`accept()` first taps Claim where found (one receipt) and accepts the
next order after it. Receipts are not spent by the bot (Upgrades tab).

The receipt of a finished delivery waits over a renovation and a
flight and is claimed on the next level. Only a flight within ~25 s
of an Accept ends the still running order without a receipt (2 of
203 orders); the bot does not wait for it.

- Truck states: available (black, nothing under it), running (black +
  green "N/M"), cooldown (grey + "Xm Ys", ~3 min), unavailable (grey)
- The button moves up when the button above it is missing, so it is
  searched in an area and tapped at the found y
- Left column buttons (truck, helper) are tapped at
  `side_button_tap_x`, right of their center: on some phones
  (OnePlus Nord 3) the column is partly hidden behind the screen edge
  and taps on the buttons' left part are ignored
- After any attempt the checks pause for `food_delivery.PAUSE_S`
  (60 s), so a failure can't loop; a delivery and its cooldown take
  longer anyway
- Failure (dialog not open / still open): it is closed with
  `popups.close_popup()`
- Success is logged only to `autoplay.log` (too frequent for
  `key_events.log`)

### Invite a helper (on by default)

Enabled by default; disable with `HELPER_INVITE_ENABLED="0"` in `.env`.
Works like Food Delivery: the loop screenshot is checked for an
available helper (person) button, the top button of the left column
(`helper_invite.is_available()`). If found, `helper_invite.invite()`
taps it, waits up to `DIALOG_TIMEOUT_S` (10 s) for the list of the
"Invite a helper" dialog ("Loading..." first) and taps the first
helper's Invite. The dialog closes by itself.

- Button states: available (black person, nothing under it), working
  (black + green countdown, ~4 min), ad offer (black + blue ad icon,
  ~30 s, never tapped), cooldown (grey + "29m 59s", ~30 min)
- The "!" badge in the button corner pulses and is outside the
  template; the template covers the line under the person, which
  tells the states apart
- Availability is confirmed on a second screenshot 1 s later, so a
  frame caught between two states can't tap the ad offer
- After a success the checks pause for `helper_invite.PAUSE_S`
  (60 s), after a failure for `helper_invite.RETRY_S` (10 min; a
  list that doesn't load costs ~15 s); failures close the dialog with
  `popups.close_popup()`
- Success is logged only to `autoplay.log`

### Collect Adventures (on by default)

Enabled by default; disable with `COLLECT_ADVENTURES_ENABLED="0"` in
`.env`. Adventures (Zeus' Feast, Hangry Pirates) give rewards for
"Complete last level" (repeats the last completed level) while the
adventure has keys; keys refill about once a day. Checked in the
first loop after the start, then every `adventures.INTERVAL_S`
(5 h); a check that hit an unexpected screen is retried after
`adventures.RETRY_S` (1 h). Flow of `adventures.collect()`:

1. Tap the party popper (first white button on the right) and verify
   the "Events" dialog by its red X.
2. Swipe the dialog to its bottom: the Events section on top varies,
   the Adventures are always last.
3. For each adventure search its key icon in the list (Zeus silver,
   Pirates brown). An ad icon instead means no free run: the
   adventure is skipped. The Enter button is tapped at a fixed offset
   from the found key, so the varying list doesn't matter.
4. In the level dialog (verified by its red X) tap the right arrow
   while it is shown, so the last level is selected.
5. Only while the counter above the buttons shows the key icon: tap
   "Complete last level". The ad icon (keys used up) is never tapped,
   it would play an ad for the run.
6. Reward cards: tap the screen center until the summary shows its
   red X (one card per tap, 1 to ~10 cards); one more tap closes the
   summary. Every tap is preceded by a check of the reward screen's
   background (Zeus dark blue, Pirates brown), so a tap never lands
   on anything else.
7. Back to step 4 (a bonus "Key" card adds a run). Then close the
   level dialog and, at the end, the "Events" dialog with their X.

- Safety limits: 30 arrow taps, 15 reveal taps, 10 runs per adventure
- Every close tap and the popper tap first check that the expected
  screen is shown (main screen = settings gear visible)
- Failure (dialog / reward screen not found): a WARNING goes to
  `autoplay.log`; reward cards still shown are tapped through (each
  tap after a check of the reward screen), then the open dialogs are
  closed with `popups.close_popup()`. Runs collected before the
  failure still go to `key_events.log`.
- Collected rewards go to `key_events.log`
  (`ADVENTURES - Collected rewards: Zeus' Feast 2x, Hangry Pirates 1x`);
  a check with nothing to collect only to `autoplay.log`
- Screenshots and measurements: `experiments/adventures/NOTES.md`

### Potion Shop event (work in progress, off by default)

Enable with `POTION_SHOP_ENABLED="1"` in `.env`. The weekly event
(Saturday-Tuesday) is a restaurant-like map with its own green coins:
ingredient stations, crates (more slots of a station), an Upgrades
dialog (customers, alchemists, Potion Kettle) and a Cauldron where
potions are brewed (each brew raises the potion's level; alchemists
carry the ingredients). The game loop's only hook is
`PotionShopWatch.play_if_due()` (`potion_shop_loop.py`): every
`EVENT_CHECK_S` (30 min) it checks `potion_shop.is_inside()` /
`is_available()`, enters it (`potion_shop.enter()`: event button,
Enter, the teal loading screen (not inside yet), Open of "Welcome to
the Potion Shop!" on a new event) and hands over to
`PotionShopLoop.run()` until the bot is no longer inside (the event
ended, or all rewards were done: then it is entered again only in the
event's last hour, see 3); then `GameLoop` repositions the restaurant.
The actions are split by screen: `actions/potion_shop.py` (event
dialog, Upgrades dialog), `actions/potion_shop_cauldron.py` (Cauldron)
and `actions/potion_shop_map.py` (map views, crates, stations). One
loop of `PotionShopLoop`:

1. Cauldron dialog open (also opens by itself with "Brew Complete!")
   -> `potion_shop_cauldron.brew()`: Claim the finished potion, read
   the Brew list (both pages; levels by `vision/level_label.py`) and
   brew the first potion of `BREW_PLAN` below its level (only a row
   with a Brew button; the order of the 21 min run of a guide video,
   see `experiments/potion_shop/NOTES.md`, levels a bit higher). Once Divine is in the list `LATE_PLAN` (Divine, Golden) is
   used; a planned potion with "Slots Full!" makes it bottle Sizzle,
   then Perfect (Active Potions tab, 1 cork). Past the plan the plan's
   active potions (level > 1) are raised further: with a lower max
   level (6 on the LG account) the slots fill up before Golden. When
   all of `LATE_PLAN` is brewed, `brew()` returns 'done'.
2. Dimmed screen -> close the dialog.
3. Right after entering and every 15 min:
   `potion_shop.is_completed()` (rewards list scrolled to the bottom,
   green check at the last reward). When done, `PotionBottlesLoop`
   (`potion_bottles_loop.py`) brews the speed potions (Swift, Instant,
   Double) to their max level ("MAX" in the Brew row) and keeps them,
   then brews and bottles the potions ordered in `potion_orders.txt`
   (`golden: 2` lines, see `potion_orders-sample.txt`; read before each
   order, the count lowered after each bottle; speed potion bottles
   last, each brewed back to the max level;
   `potion_shop_cauldron.bottle_or_brew()`, Cauldron every 30 s), then
   `potion_shop.leave()` (Exit). In the event's last hour (it ends on
   Wednesday 00:00 local time, `seconds_to_final_bottles()`) it bottles
   all active potions instead (`potion_shop_cauldron.bottle_all()`;
   they are lost with the event).
4. Red "!" on the Cauldron button -> `brew()` (retried after 15 s,
   only every 5 min after 3 checks without a brew: the badge also
   shows when the plan is done); also every 5 min without a look, as
   the badge may be gone while the Cauldron idles (`CauldronWatch`).
5. Upgrades badge -> `potion_shop.buy_upgrades()`: the first affordable
   of the dialog's 4 visible rows, again and again; "+N Customer(s)"
   rows (template `potion_shop_upgrade_customer`) only the first two,
   the rest once brewing is done (the video's order: more customers
   keep the alchemists from carrying the ingredients). A bought
   "<station> profit xN" row (`potion_shop_upgrade_<station>`, the
   icon with a price tag; an exact match tells it from the "made
   faster" clock) has the station's popup read again
   (`StationFocus.profit_changed()`).
6. Every 2nd loop `potion_shop_map.open_crates()` (crates in a shadow by
   `potion_shop_crate_shadow` when no lit one is found).
7. End game (`EndGame`), once Beetle Juice is MAX
   (`potion_shop_map.is_station_max()`, its popup; looked at every
   5 min): only the first of `FOCUS_STATIONS` (Spider Silk, Mystic
   Mushrooms, Frog) that isn't MAX is upgraded, in the cellar; for one
   of `LAST_UPGRADES` only after its last upgrade has
   left the Upgrades dialog (`has_last_upgrade()`), coins are saved
   meanwhile. When all are MAX the loop goes on as below.
8. Every minute the cellar below the shop:
   `potion_shop_map.show_cellar()`, then its crates and stations for up
   to 3 loops, back by `show_shop()`.
9. The map is taller than the screen. `show_shop()` / `show_cellar()`
   scroll it until a landmark (counter decoration, barrel, skull above
   the counter, cellar entrance; each with its place on the shop view)
   is at the view's offset, measuring after every swipe; the shop view
   is restored when it was out of place in 2 loops in a row.
10. `StationFocus.survey()` on the shop and cellar views: every 10 min
    (and after a profit upgrade or its own upgrade) each station's
    popup is opened (`potion_shop_map.read_station()`) and read by
    `vision/station_popup.py` (profit of an item, time, price of the
    next level; characters compared with the samples in
    `matching_screenshots/station_popup_chars/`). The focus is the
    station with the most profit per coin of its next level.
    `StationFocus.upgrade()` then taps only the focused station's arrow
    (`potion_shop_map.station_arrow()`, coords
    `potion_shop_<station>_station` moved by the map's scroll), the
    coins are saved for it until
    it had no arrow for 3 min (MAX, expensive levels); without a focus
    or after that all arrows (`stations.upgrade()`, also unlocks new
    stations). On the shop view `potion_shop_map.shop_icons()` adds
    Beetle Juice's arrow, below `station_icon_max_y` on the LG G6.

- Never tapped: Boost (ad), Activate / Pass (real money)
- Not done yet: speed boosts
- Screenshots, flow and the strategy found on the web:
  `experiments/potion_shop/NOTES.md`

## Stale State Recovery

Handled by `StaleWatch` in `actions/stale.py`. The loop counts loops
without a station icon (`found_nothing()`, reset by `found_work()`),
`check()` acts on the count at the start of every loop:

- **`idle_loops == LOW_ICON_LOOPS`** (5): `scroll_to_low_icon()`, when
  a station's icon is seen below the tappable area. A cheap station
  affordable again every 5-10 loops can keep the search below from ever
  starting.
- **`idle_loops >= SEARCH_SWIPE_LOOPS`** (15), every
  `SEARCH_SWIPE_EVERY` (5th) loop after: swipe pattern to reveal
  hidden elements
- **`idle_loops > RECOVERY_LOOPS`** (50):
  bring the game to the foreground (`device.start_app()`), claim
  the "Restaurant Race ended!" reward if shown, close up
  to `RECOVERY_POPUP_CLOSE_TRIES` (3) dialogs by their red X (a dialog
  may block the game), tap "Open" of a first stand when it is shown
  (e.g. "Welcome to the Moon!" of an event) and tap the null spot,
  then reset
  `idle_loops` to 0, so this repeats once per ~50 empty
  loops (~4 min), not on every loop. `start_app()` only brings a
  running game to the foreground.
- **Restart of a stuck game** (`_restart()`), when the recovery didn't
  help:
  - `FRONT_CHECK_DELAY_S` (4 s) after the recovery, the window in front
    (`device.focused_window()`, `dumpsys window`) is another window of
    the game than its `GAME_ACTIVITY`, e.g. its ad: the game shows an
    ad nobody closed again whenever it is brought to the foreground
    (2026-11-03: the helper's "+4m" ad, shown again 3 s after each
    recovery); restarted at once
  - or `RESTART_RECOVERIES` (6) recoveries in a row without a station
    upgrade between them (~25 min; counted by `_recoveries`, reset by
    `found_work()` and `reset()`). Waiting for coins took at most 7-8
    recoveries in 3 weeks of logs, a stuck game 16 to 280 (the Xiaomi
    stood the whole night of 2026-10-24).

  The last screenshot is saved to `logs/stuck_<date_time>.png` (the
  newest `STUCK_SCREENSHOTS_KEPT` (10) kept), the restart is logged as
  FATAL (`autoplay.log` and `key_events.log`, it should not happen),
  then the game is force-stopped (`close_app()`), started again and
  `wait_until_ready()` waits for it (closing the offline earnings
  dialog). `check()` returns True and `GameLoop._game_restarted()`
  starts a new `LateDialogWatch` and moves the restaurant into place
  again (`needs_reposition`). Another restart comes after 6 more
  recoveries at the earliest, so a game that stays stuck isn't
  restarted over and over.

Swipe pattern cycles through 9 down-swipes then 9 up-swipes
(`SWIPES_PER_DIRECTION = 9`), each 650px at reference resolution —
chosen so the total distance per direction spans the tallest level
before reversing (7 stopped short of the bottom of the last Paris
level, so its last station was never reached).

## Error Recovery

`GameLoop.run()` catches an unexpected exception of `play_once()`
(e.g. the game crashed, the bot tapped the home screen and another
app came up in landscape: an empty screenshot crop). `_recover()`
logs it with its traceback (autoplay.log, one line in key_events.log),
brings the game back (`device.start_app()`, which starts it again after
a crash) and waits for it (`start_dialogs.wait_until_ready()`). Up to
`RECOVERY_TRIES` (2) errors in a row are recovered from; a loop played
without an error resets the count, the next error ends the bot ("Bot
crashed", as before). Ctrl+C and SIGTERM are not caught.

## Level Transition Flow

`levels.go_to_next_level()` in `actions/levels.py`:

### Same-city level (renovate):
1. Detect `go_next_level_icon` template (threshold 0.95)
2. Click next level button -> renovate -> wait for the first stand's
   "Open" button and tap it
3. Open the chests one by one while the chest icon is shown
   (`chests.open_all()`)

### New city (fly):
1. Detect `fly_next_city_icon` template (threshold 0.95)
2. Click next level -> fly -> wait for the "Welcome to <city>" dialog's
   "Okay" button and tap it -> wait for the first stand's "Open"
   button and tap it
3. Open the chests one by one while the chest icon is shown
   (`chests.open_all()`)

### Waiting for the "Okay" / "Open" buttons:
`levels._wait_and_tap()` polls the button's template every second,
up to `WELCOME_OKAY_TIMEOUT_S` (60 s; the flight animation takes
~15-19 s) for `welcome_city_okay` and `OPEN_BUTTON_TIMEOUT_S` (45 s)
for `open_button`, so slow renovate / fly animations no longer leave
a dialog open. If the button never shows up (e.g. it was tapped by
hand), its position is tapped anyway, a WARNING goes to both
`autoplay.log` and `key_events.log` and the bot continues.

### After transition:
`GameLoop._no_station_to_upgrade()` resets the loop state:
`stale.reset()` (idle loops and swipe pattern), `needs_reposition=True`,
`popular_dish_waits_for_upgrade=True`

## Upgrades (upgrade menu)

`upgrades.buy_if_available()` in `actions/upgrades.py`:

1. Every loop that reaches the upgrade step (late start dialogs, Food
   Delivery and helper invites end a loop early) checks the loop screenshot
   for the red badge on the upgrade button (bottom right), shown
   while an upgrade can be bought. The badge pulses (size, tilt), so
   its red pixels are counted (`_has_badge()`); template
   matching missed ~1/3 of the frames.
2. The null spot is tapped first: a station popup left open by the
   station upgrades stays open under the Upgrades dialog and, after it
   is closed, hides the station's upgrade icon (the loop then finds
   nothing to upgrade). If the dialog does not open (red X not found,
   `_is_dialog_open()`), the null spot is tapped instead of
   the X, which would land on the restaurant.
3. The menu is opened (`DIALOG_OPEN_DELAY_S`, 0.5 s) and,
   before every round, a screenshot checks the first row's buy button
   (`_is_first_affordable()`): blue = tap it
   `TAPS_PER_CHECK` (10) times, grey = too expensive, close
   the menu. A bought upgrade leaves the list and the next one moves
   to the first row. A dialog that did not open gets no taps. At most
   `MAX_TAPS` (50) taps (a new level has many cheap
   upgrades).
4. After closing, the bot waits `DIALOG_CLOSE_DELAY_S`
   (0.8 s) for the dialog to fade out before the next screenshot;
   otherwise the station icons are hidden and the stations are skipped.

A usual visit takes ~5 s (2 checks + 5 taps + fade-out). Before, the
menu was opened only every 5th iteration (~1 min with several
stations, as each station takes ~4 s) and tapped blindly 10x
(~4.7 s; 50x after a new level).

## Station Upgrade Logic

`stations.upgrade()` in `actions/stations.py`:

For up to `STATIONS_PER_LOOP` (3) station icons per loop, picked at
random:
1. Tap the station icon (with Y offset)
2. Long press above it (`BETTER_FOOD_HOLD_MS`, 6000 ms) to trigger
   the "buy better food" menu
3. Dismiss (null spot, or a tap left of the icon above
   `station_icon_tooltip_y`)

Taps are kept `side_button_zone_width_x` away from the left screen edge
and `right_button_zone_width_x` from the right one (its event buttons
with red badges cover the right part of a station popup's button).
`stations.find_icons()` ignores icons below `station_icon_max_y` and
near the club button (bottom left).

## Layout Adjustment Functions

| Function | Purpose | Trigger |
|----------|---------|---------|
| `stations.reposition_after_new_level()` | Swipe the topmost icon to `station_icon_tooltip_y`; an icon at the right wall to below the right button column instead (it was hidden behind the buttons there) | Once after a new level, when station icons first appear (`needs_reposition`) |
| `stations.scroll_if_icons_too_high()` | Swipe up a little if an icon is near the top edge | Every loop with an icon at or above `station_icon_min_y` |
| `stations.scroll_from_right_buttons()` | Swipe the restaurant down until an icon at the right wall is below the right button column (a tap beside it opens a button's dialog, e.g. the Treasure Truck) | A loop with an icon within `right_wall_icon_zone_width_x` of the right edge above `right_button_column_bottom_y`; not twice in a row |
| `stations.scroll_to_low_icon()` | Swipe the restaurant up until the topmost icon below `station_icon_max_y` (not the bottom bar's red badges, from `bottom_bar_badge_min_y` down) is below the right button column | After `LOW_ICON_LOOPS` (5) idle loops; before a stale search swipe, in its place when such an icon is seen |

## Popup Closing

`popups.close_popup()` in `actions/popups.py`:
- Uses `popup_close_cross` template (red X button)
- Taps center of detected button
- Re-captures screenshot after closing
- Called every 150 loops, in `wait_until_ready()` for start dialogs
  with a red X, in `close_dimming_dialogs()`, in the stale recovery
  (`StaleWatch`, up to 3 popups) and by the optional features to close
  their dialogs
