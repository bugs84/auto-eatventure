"""Stations: finding their upgrade icons, upgrading them and scrolling
the restaurant to them."""

import logging
import random
import time

from auto_eatventure.actions import helper_ad
from auto_eatventure.coords.geometry import Point, Swipe
from auto_eatventure.vision.upgrade_icons import find_upgrade_icons

log = logging.getLogger(__name__)

# Stations upgraded in one loop, at most
STATIONS_PER_LOOP = 3
# One hold buys levels faster and faster; 3 s left 3 of 4 stations
# affordable again in the next loop
BETTER_FOOD_HOLD_MS = 6000


def find_icons(game):
  """Points of the station upgrade icons that can be tapped (none on
  a screen dimmed by a dialog)."""
  coords = game.coords
  icons = find_upgrade_icons(
    game.screen.hsv, coords.upgrade_arrow_min_height_y,
    coords.upgrade_arrow_max_height_y)
  tappable = [icon for icon in icons
              if icon.y <= coords.station_icon_max_y
              and not _is_near_club_button(coords, icon)]
  log.debug('Station icons %s, tappable %s',
            [tuple(icon) for icon in icons],
            [tuple(icon) for icon in tappable])
  return tappable


def upgrade(game, icons):
  """Upgrade up to STATIONS_PER_LOOP stations, picked at random."""
  icons = random.sample(icons, len(icons))
  for icon in icons[:STATIONS_PER_LOOP]:
    log.info('Upgrading food item at (%d, %d)', *icon)
    _upgrade_one(game, icon)


def _upgrade_one(game, icon):
  """Open the station's popup, hold its upgrade button, close the
  popup. All three by the same screenshot, so none of them touches the
  helper's ad button blindly (helper_ad); the rest is then left out."""
  coords = game.coords
  station = Point(
    icon.x + coords.station_tap_shift_x,
    icon.y + coords.station_tap_offset_y + coords.station_tap_shift_y)
  hold = Point(
    _away_from_side_buttons(
      coords, icon.x + coords.better_food_hold_offset_x),
    icon.y - coords.better_food_hold_offset_y)
  if icon.y < coords.station_icon_tooltip_y:
    close = Point(
      _away_from_side_buttons(
        coords, icon.x - coords.better_food_tap_offset_x),
      icon.y + coords.station_tap_offset_y)
  else:
    close = game.null_spot

  if not helper_ad.may_touch(game, station):
    return
  game.device.tap(station)
  time.sleep(0.2)
  if not helper_ad.may_touch(game, hold):
    return
  game.device.long_press(hold, BETTER_FOOD_HOLD_MS)
  time.sleep(0.4)
  if not helper_ad.may_touch(game, close):
    return
  game.device.tap(close)
  time.sleep(0.2)


def reposition_after_new_level(game, icons):
  """Swipe the topmost icon down to the tooltip boundary.

  Called once after a new level starts, when icons are first found.
  """
  log.info('Repositioning layout after new level')
  top_icon = min(icons, key=lambda icon: icon.y)
  game.device.swipe(Swipe(
    top_icon, Point(top_icon.x, game.coords.station_icon_tooltip_y)))
  time.sleep(3)
  game.device.start_app()
  time.sleep(3)
  game.screen.capture()


def scroll_if_icons_too_high(game, icons):
  """Swipe up a little when an icon is too close to the top.

  Returns True when the restaurant was scrolled (the icons moved).
  """
  if all(icon.y > game.coords.station_icon_min_y for icon in icons):
    return False
  log.info('Adjusting layout — icons too high')
  game.device.swipe(game.coords.swipe_little_up)
  time.sleep(3)
  game.device.start_app()
  time.sleep(1)
  game.screen.capture()
  return True


def scroll_from_right_buttons(game, icons):
  """Swipe the restaurant down until the topmost icon beside the right
  button column is below it: there the tap on its station would open
  a button's dialog instead (the Treasure Truck's offers).

  Returns True when the restaurant was scrolled (the icons moved).
  """
  coords = game.coords
  beside = [icon for icon in icons if _is_beside_right_buttons(coords, icon)]
  if not beside:
    return False
  log.info('Adjusting layout — icon beside the right buttons')
  top_icon = min(beside, key=lambda icon: icon.y)
  swipe_x = coords.swipe_little_up.start.x
  game.device.swipe(Swipe(
    Point(swipe_x, top_icon.y),
    Point(swipe_x, coords.right_button_column_bottom_y
          + coords.right_button_column_clearance_y)))
  time.sleep(3)
  game.device.start_app()
  time.sleep(1)
  game.screen.capture()
  return True


def _is_beside_right_buttons(coords, icon):
  """Whether the icon is at the right wall next to the right button
  column."""
  wall_x = coords.screen_width - coords.right_wall_icon_zone_width_x
  return icon.x >= wall_x and icon.y < coords.right_button_column_bottom_y


def _is_near_club_button(coords, icon):
  """Whether the icon's station box would overlap the club button
  (bottom-left corner), so it couldn't be opened."""
  return (icon.x < coords.side_button_zone_width_x
          and icon.y > coords.club_button_zone_top_y)


def _away_from_side_buttons(coords, x):
  """Nudge x toward the center, away from the side UI buttons
  (restaurant race, food boxes, etc.) pinned to the screen edges."""
  left = coords.side_button_zone_width_x
  right = coords.screen_width - coords.right_button_zone_width_x
  return max(left, min(x, right))
