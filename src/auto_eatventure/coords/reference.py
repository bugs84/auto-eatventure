"""Screen positions at the reference resolution (1220x2712).

ScaledCoords scales them to the phone's resolution: Point, Region and
Swipe values and numbers ending in _x or _y. Other values are not
scaled.

The game scales its UI by the screen width; on a phone with another
aspect ratio only the room between the top bar and the bottom bar
changes. So each position says where it stays:

- Top(...): at the top, below the status bar (top bar, side button
  columns, full screen dialogs' corners)
- Bottom(...): at the bottom (bottom button bar)
- plain Point / Region / Swipe: centered between them (dialogs, the
  restaurant)

A plain number ending in _y is a size (a height, an offset); a y
position given as a number is wrapped in Top, Bottom or Center. A
Point or Region relative to another position (e.g. an icon found on
the screen) is wrapped in Offset: scaled like a size.
"""

# Lowercase names: they are positions, read through ScaledCoords
# pylint: disable=invalid-name

from auto_eatventure.coords.geometry import (
  Bottom, Center, Offset, Point, Region, Swipe, Top)

REFERENCE_WIDTH = 1220
REFERENCE_HEIGHT = 2712
# y of the top bar's black line at the reference (Xiaomi: 226 at
# 1080x2400). Top positions move with the line measured at start.
TOP_BAR_LINE_Y = 255

# ── Restaurant screen ─────────────────────────────────────────────────

# White settings gear (top right). A dialog dims it, so it tells
# whether a dialog covers the screen (station popups don't dim it).
settings = Top(Point(1134, 161))
settings_roi = Top(Region.around(settings.value, 30, 30))

# Empty spot (restaurant just below the top bar) tapped to close
# station popups. y is only a fallback: the status bar height differs
# between phones, so at start the spot is placed below the top bar's
# black line (actions/null_spot.py). Too high, the top bar catches the
# tap and the popup stays open (OnePlus Nord 3); too low, it can hit a
# customer bubble, whose Investor dialog starts an ad with Claim
# (Xiaomi at y=340, 301 there).
null_spot_fallback = Top(Point(886, 278))

# The top bar ends with a black line across the screen. Shorter runs of
# black rows are gaps between HUD elements, not the line (Xiaomi: 13
# rows; one row under two dialogs).
top_bar_line_min_rows_y = 5
# The null spot is this far below the line: still on the restaurant
# (the top bar catches taps, popups stay open) but above the tables,
# whose customer bubbles open dialogs (Investor's Claim starts an ad)
null_spot_below_top_bar_y = 22

# ── Start dialogs ─────────────────────────────────────────────────────

close_offline_earnings = Point(974, 1012)
# "Close Game" of "Restart required!", after "Use Cloud" (cloud save)
cloud_save_close_game_button = Point(610, 1576)

# ── Upgrades dialog ───────────────────────────────────────────────────

upgrade_button = Bottom(Point(1093, 2524))
# Red badge on the upgrade button (shown while an upgrade can be
# bought). The badge pulses, the area fits its largest size.
upgrade_badge_roi = Bottom(Region(971, 2407, 1107, 2542))

# Buy button of the first row in the Upgrades dialog
first_upgrade_buy = Point(968, 1115)
first_upgrade_buy_roi = Region.around(first_upgrade_buy, 100, 34)

close_upgrades = Point(1035, 908)
close_upgrades_roi = Region.around(close_upgrades, 40, 40)

# ── Next level / next city ────────────────────────────────────────────

next_level_button = Bottom(Point(127, 2521))
renovate_button = Point(593, 1912)
fly_next_city_button = Point(593, 1892)
# "Okay" of the "Welcome to <city>" dialog after a flight
welcome_okay_button = Point(618, 1695)
# "Open" of the first stand after a renovation or a flight
first_stand_open_button = Point(604, 1604)

chest = Top(Point(110, 734))
close_chest = Top(Point(1127, 200))

# ── Station upgrade icons ─────────────────────────────────────────────

# Height range of the white arrow in the pulsing red upgrade icon
# (measured on screen 23-39 on Xiaomi, 27-44 on OnePlus Nord 3)
upgrade_arrow_min_height_y = 22
upgrade_arrow_max_height_y = 48

# Icons below this y are ignored: keeps taps off the club button and
# off the red badge of the bottom Upgrades button, which looks like a
# station upgrade icon (~2474)
station_icon_max_y = Bottom(2200)
# Icons from this y down are that red badge, not a station's icon (a
# station's icon was seen down to 2437, 2026-12-16)
bottom_bar_badge_min_y = Bottom(2450)
# Icons below this y AND within the left side button zone are ignored
# (their station box may overlap the club button in the bottom-left
# corner)
club_button_zone_top_y = Bottom(2029)
# Icons above this y are too close to the top of the viewport and
# trigger a swipe up
station_icon_min_y = Top(1100)
# Icons above this y need a special tap to avoid the tooltip
station_icon_tooltip_y = Top(1240)

# Y offset when tapping a station icon to open its upgrade menu
station_tap_offset_y = 22
# Small shift of the station icon tap to avoid tapping an adjacent
# station when two stations are close together
station_tap_shift_x = 2
station_tap_shift_y = 2
# Click-and-hold gesture that opens the "buy better food" menu,
# relative to the station icon (right of it, above it)
better_food_hold_offset_x = 20
better_food_hold_offset_y = 130
# Tap on the "buy better food" button, left of the station icon
better_food_tap_offset_x = 110

# Width of the side UI buttons (restaurant race, food boxes, etc.)
# pinned to the left/right screen edges. Station taps are kept at least
# this far from either edge to avoid triggering them.
side_button_zone_width_x = 180
# The right button column is wider: its event buttons (Treasure Truck,
# ...) have red "!" badges sticking out to the left. With five buttons
# the column reaches down to the stations and covers the right part of
# a station popup's button; a hold 180 from the edge then opened the
# Treasure Truck's offers instead of unlocking the station (LG stood
# for hours on 2026-12-09 and -10).
right_button_zone_width_x = 290
# A station at the right wall has its icon this close to the right edge
# (~170-185); the next stations are ~130 further. Beside the column the
# tap on such a station lands on a button (the Treasure Truck right of
# the icon), so the restaurant is first scrolled until the icon is below
# the column and this far below it. The column's end changes with the
# running events: with five buttons 1356 (the Treasure Truck last) or
# 1416 (the race flag above it), with six buttons 1565 (the truck last,
# seen 2026-12-12), so ~1625 with the flag too.
right_wall_icon_zone_width_x = 200
right_button_column_bottom_y = Top(1660)
right_button_column_clearance_y = 60

# ── Restaurant scrolling ──────────────────────────────────────────────
# Distance kept to 650px: the usable playfield height (excluding side
# buttons/ad banner zones) is only ~820px, so a swipe close to that
# length would risk jumping straight over a row of stations. 650px
# leaves ~170px (~20%) overlap between consecutive swipes.

swipe_down = Swipe(Point(646, 1889), Point(646, 1239))
swipe_up = Swipe(Point(646, 604), Point(646, 1254))
swipe_little_up = Swipe(Point(646, 604), Point(646, 1133))

# ── Left button column ────────────────────────────────────────────────
# Taps on the left button column (helper, Food Delivery truck) use this
# x, right of the buttons' center (~75). Not side_button_zone_width_x,
# which keeps station taps away from the side buttons. On some phones
# (OnePlus Nord 3) the column is partly hidden behind the screen edge
# and taps on the buttons' left part (< ~90) are ignored.
side_button_tap_x = 120

# ── Active Skills / Popular Dish ──────────────────────────────────────
# Black skill circle at the top center opens the Active Skills dialog.
# Single circle while all skills are ready (cooldown resets on every
# renovation / fly to a new city); it splits into two circles while
# Popular Dish is active or cooling down.
skills_circle = Top(Point(610, 325))

# Select / Start / Stop button of the Popular Dish row (same position).
# Its search area keeps the Sold Out row's own Select button (~305px
# lower) out of the match.
popular_dish_button = Point(942, 1385)
popular_dish_button_roi = Region.around(popular_dish_button, 175, 90)

# First (leftmost) tile in the "Select a dish" dialog. The grid has up
# to 3 tiles per row and is centered, so the first tile moves with the
# number of dishes: 3+ dishes / 2 dishes / 1 dish. Tapping a gap or a
# grey (unavailable) tile does nothing, so they are tried in order.
first_dish_candidates = (
  Point(360, 1304), Point(486, 1304), Point(610, 1304))

# ── Food Delivery ─────────────────────────────────────────────────────
# Truck button in the left button column. It moves up when the button
# above it is missing, so it is searched in this area.
food_delivery_roi = Top(Region(0, 283, 226, 960))

# Search areas of the plain Accept button of the three orders in the
# "Delivery" dialog, top to bottom (485 apart). The first one is at
# y ~1171; in the dialog with the receipt counter and the Delivery /
# Upgrades tabs (seen on one phone since 2026-12-09) the orders are ~90
# higher, at ~1080. A VIP order has only an Accept for an ad, ~155 to
# the right: outside the areas.
food_delivery_accept_rois = (
  Region(463, 1001, 757, 1250),
  Region(463, 1486, 757, 1735),
  Region(463, 1971, 757, 2220))

# Search area of the Claim button of "Order completed!" (at ~1608),
# which covers the first order in the dialog with the receipt counter
food_delivery_claim_roi = Region(400, 1470, 820, 1750)

# ── Invite a Helper ───────────────────────────────────────────────────
# Helper (person) button, the top one in the left button column
helper_button = Top(Point(side_button_tap_x, 434))
# Search area of the "available" template (lower part of the button:
# person's body + the empty line where a countdown / ad icon would be)
helper_roi = Top(Region(0, 400, 170, 560))
# The line under the person where the countdown of a working helper is
helper_countdown_roi = Top(Region(25, 476, 129, 510))
# The ad button "+4 min" of the helper's dialog (the dialog opens when
# a tap hits the helper walking around the restaurant), with a margin;
# the Investor's offer has its ad button there too (a tap at y ~1750
# most likely started an ad, 2026-12-20)
helper_ad_button_area = Region(370, 1735, 852, 1940)

# Search area of the first helper's Invite button in the "Invite a
# helper" dialog. The area covers the first row, but not the second
# row (~230 px lower).
helper_invite_roi = Region(657, 840, 951, 1130)

# ── Adventures ────────────────────────────────────────────────────────
# Party popper, the first white button in the right column; it opens
# the "Events" dialog with the Adventures at the bottom
events_button = Top(Point(1141, 429))

# Red X of the "Events" dialog and of an adventure's level dialog
# (e.g. "Feast on Olympus"); the red share around it tells which one
# is open
events_close = Point(1056, 797)
events_close_roi = Region.around(events_close, 34, 34)
adventure_level_close = Point(971, 734)
adventure_level_close_roi = Region.around(adventure_level_close, 34, 34)

# Swipe inside the "Events" dialog to its bottom (Adventures are last)
events_scroll = Swipe(Point(610, 1717), Point(610, 859))

# Search area of the adventures' key icons in the "Events" dialog;
# the Events section above them varies, so they are searched for
events_list_roi = Region(68, 791, 1152, 2181)
# An adventure's Enter button relative to the center of its key icon
adventure_enter_offset_x = 70
adventure_enter_offset_y = 118

# Level dialog: right arrow (shown when the last level is not
# selected), keys counter icon (key or ad) and "Complete last level"
adventure_right_arrow = Point(898, 1045)
adventure_right_arrow_roi = Region.around(adventure_right_arrow, 73, 96)
adventure_counter_roi = Region(474, 1751, 723, 1876)
adventure_complete_last = Point(412, 1949)

# Full screen reward cards: taps reveal them one by one, then the
# summary shows a red X in the top right corner. An empty area of the
# screen's background tells the reward screen.
adventure_reward_bg_roi = Top(Region(0, 395, 181, 621))
adventure_reveal_tap = Point(610, 1356)
adventure_summary_close_roi = Top(Region.around(Point(1118, 186), 56, 56))

# ── Events the bot does not play (left when entered by mistake) ──────
# The event's button is in the right column (its place depends on the
# buttons above it); it is found by the green countdown under it and
# tapped this much above the countdown. Its dialog is the Potion
# Shop's (potion_shop_enter_exit).
event_button_roi = Top(Region(1080, 280, 1220, 1250))
event_button_above_countdown_y = 60

# ── Potion Shop event ─────────────────────────────────────────────────
# The event's cauldron button in the right column (main screen: 3rd
# white button, inside the event: 2nd); its place depends on the
# buttons above it, so it is searched in the column
potion_shop_button_roi = Top(Region(1080, 280, 1220, 1250))
# Enter (main screen) and Exit (inside the event) of the "Potion Shop"
# dialog, at the same place
potion_shop_enter_exit = Point(610, 2054)
potion_shop_enter_exit_roi = Region.around(potion_shop_enter_exit, 180, 80)
# Red X of the "Potion Shop" dialog
potion_shop_dialog_close = Point(1057, 660)
# Its list of rewards, scrolled to the bottom by a few swipes: the last
# reward (all stations level 1000) gets a green check when done
potion_shop_rewards_swipe = Swipe(Point(452, 1808), Point(452, 1017))
potion_shop_last_reward_roi = Region.around(Point(810, 1836), 90, 79)
# Green event coin left of the coin counter: shown only inside
potion_shop_coin_roi = Top(Region(100, 60, 300, 260))
# Bottom of the screen: plain teal on the event's loading screen ("Get
# ready to stir up some trouble!"), the bottom bar inside
potion_shop_loading_roi = Bottom(Region(60, 2450, 1160, 2650))

# Cauldron button (2nd from the right in the bottom bar, after a
# Potion Kettle was bought) and its red "!" badge (a potion can be
# brewed); the badge area mirrors upgrade_badge_roi
potion_shop_cauldron_button = Bottom(Point(915, 2556))
potion_shop_cauldron_badge_roi = Bottom(Region(793, 2439, 929, 2574))
# Cauldron dialog (full screen, so at the top): Brew tab, the list of
# potions (icons on the left, Brew / Claim buttons on the right, level
# with the icon) and the red X
potion_shop_brew_tab = Top(Point(184, 625))
potion_shop_brew_list_roi = Top(Region(900, 900, 1190, 2712))
potion_shop_potion_icons_roi = Top(Region(30, 900, 260, 2712))
# A potion's level label ("Lvl 3") relative to its icon's center; in
# the Brew list it shows the level the next brew makes
potion_shop_level_label = Offset(Region(-82, 76, 87, 132))
# The Brew list is longer than the screen (Divine, Golden, ... below)
potion_shop_brew_list_swipe = Top(Swipe(Point(610, 2260), Point(610, 1017)))
# Active Potions tab: the active potions, each with a Bottle button
# (relative to its icon's center like the level label)
potion_shop_active_tab = Top(Point(429, 633))
potion_shop_bottle_row = Offset(Region(731, -20, 1013, 115))
potion_shop_cauldron_close = Top(Point(1130, 249))
potion_shop_cauldron_close_roi = Top(Region.around(
  potion_shop_cauldron_close.value, 40, 40))

# The event's map is taller than the screen. The shop with all its
# stations fits on it when its landmarks are at their _y: the ink, quill
# and books on the counter's right part (hidden by the customers' prices
# when the counter is full), the barrel in the bottom left corner and
# the skull on the wall above the counter (shown only when the map is
# scrolled too far up). Each is searched in its column and moved there
# by swipes on the floor right of the kettle (no station there).
potion_shop_landmark_roi = Region(780, 230, 1050, 2450)
potion_shop_landmark_y = Center(548)
potion_shop_barrel_roi = Region(80, 230, 400, 2450)
potion_shop_barrel_y = Center(2133)
potion_shop_skull_roi = Region(400, 230, 820, 2450)
potion_shop_skull_y = Center(6)
# Below the shop the cellar ("Dig a Cellar" upgrade) has more stations:
# its landmark is the barrel with a candle at its entrance (_y on the
# shop view like the others); the cellar view is the map scrolled to
# potion_shop_cellar_view_y (offset from the shop view).
potion_shop_cellar_roi = Region(150, 230, 700, 2450)
potion_shop_cellar_y = Center(2754)
potion_shop_cellar_view_y = -1970
# Stations by their upgrade arrow: the shop's on the shop view, the
# cellar's on the cellar view. Tapped like an arrow, a station shows a
# popup above it (up to _popup_y), "MAX" at level 1000.
potion_shop_bat_station = Point(72, 757)
potion_shop_dragon_station = Point(1070, 1142)
potion_shop_unicorn_station = Point(72, 1334)
potion_shop_djinn_station = Point(1070, 1334)
potion_shop_mermaid_station = Point(627, 1718)
potion_shop_beetle_station = Point(959, 2122)
potion_shop_water_station = Point(183, 1040)
potion_shop_spider_station = Point(848, 852)
potion_shop_frog_station = Point(738, 1716)
potion_shop_mushrooms_station = Point(1071, 1236)
potion_shop_station_arrow_x = 113
# A locked station (or slot) is a dashed tile below its arrow: its top
# left corner (templates potion_shop_locked, _cellar) is looked for
# this far left, right and below of the arrow
potion_shop_locked_left_x = 70
potion_shop_locked_right_x = 90
potion_shop_locked_below_y = 130
# Empty floor of the cellar view left of the frogs, outside the popups
# of Spider Silk (top, over the null spot), Mushrooms (right) and Frog
# (middle): a tap there closes them
potion_shop_cellar_floor = Point(339, 1638)
# Floor right of the Cauldron: tapped to close a station popup
potion_shop_floor = Point(881, 1329)
# Icons of the Upgrades dialog's rows (potion_shop_upgrade_* templates)
potion_shop_upgrades_roi = Region(60, 980, 420, 2000)
# Icon of the first row ("+N Customer(s)" rows show a customer) and the
# distance between the rows (their buy buttons: first_upgrade_buy_roi)
potion_shop_upgrade_icon_roi = Region(60, 1015, 420, 1215)
potion_shop_upgrade_row_y = 203
potion_shop_station_popup_y = 508
# Shortest swipe that moves the map (a shorter one may tap a station)
potion_shop_min_swipe_y = 60
# A popup with its level under the top bar is shown this far below it:
# its profit then clear of the chest icon below the top bar
potion_shop_popup_margin_y = 60
# The kettle's top on the shop view (always shown; its part on the
# cellar view is the cellar's floor): found again after a swipe it
# tells how far the map moved
potion_shop_map_band = Region(400, 900, 820, 1150)
# A popup with its price under the event's buttons at the screen's edge
# (the chest, its timer) is scrolled this far down, below them
potion_shop_cover_scroll_y = 220
potion_shop_aligned_y = 25
potion_shop_max_swipe_y = 1000
potion_shop_swipe_x = 830
potion_shop_swipe_from_y = Center(1469)

# Station popups (vision/station_popup.py): the Upgrade button's least
# width and its height range, the profit row above it and the widest
# gap inside a number
station_popup_button_min_x = 350
station_popup_button_min_y = 90
station_popup_button_max_y = 220
station_popup_row_above_y = 150
station_popup_row_gap_y = 10
station_popup_gap_x = 25
station_popup_cover_margin_x = 10
# "Level N" of a station popup: this far above its button
station_popup_level_top_y = 355
station_popup_level_bottom_y = 270
# Buttons of the Upgrades dialog's rows are narrower than a popup's;
# the dialog's buttons and its scroll
upgrade_row_button_min_x = 200
potion_shop_upgrade_buttons_roi = Region(780, 750, 1130, 1900)
potion_shop_upgrades_swipe = Swipe(Point(610, 1590), Point(610, 1100))
# The event's coin counter (light, right of the coin) and its border
potion_shop_coins_roi = Top(Region(220, 0, 640, 260))
coin_counter_margin_y = 7
