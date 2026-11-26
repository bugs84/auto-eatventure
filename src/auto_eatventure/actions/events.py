"""Weekly events the bot does not play (e.g. Moon): when it gets into
one by mistake, it leaves it. The Potion Shop is such an event too, but
that one is played (potion_shop.py)."""

import logging
import time

from auto_eatventure.actions import popups, potion_shop
from auto_eatventure.coords.geometry import Point
from auto_eatventure.logger import key_log

log = logging.getLogger(__name__)

# Green of the countdown ("2d 23h") under the event's button; nothing
# else in the right column has it (measured on the Moon event)
COUNTDOWN_GREEN = [((62, 150, 150), (68, 225, 195))]
# The countdown covers ~0.9% of the right column, 0% without it
COUNTDOWN_MIN_RATIO = 0.003
# The red Exit of the event's dialog
EXIT_THRESHOLD = 0.8
# Time for the event's dialog to open
DIALOG_DELAY_S = 2
# Time for the main screen to load after Exit
LEAVE_DELAY_S = 20


def is_inside(game):
  """The bot is inside an event: its green coin is shown instead of the
  gold one (every event has it, see potion_shop.is_inside())."""
  return potion_shop.is_inside(game)


def leave(game):
  """Leave the event: its button in the right column, then Exit of its
  dialog. Returns True when left."""
  coords = game.coords
  label = game.screen.color_center(
    coords.event_button_roi, COUNTDOWN_GREEN, COUNTDOWN_MIN_RATIO)
  if label is None:
    log.warning('Inside an event, but its button was not found')
    return False
  log.info('Inside an event the bot does not play, leaving it')
  game.device.tap(
    Point(label.x, label.y - coords.event_button_above_countdown_y))
  time.sleep(DIALOG_DELAY_S)
  game.screen.capture()
  if not game.screen.has('potion_shop_exit',
                         coords.potion_shop_enter_exit_roi,
                         EXIT_THRESHOLD):
    # Not the event's dialog: nothing in it is tapped (a shop offer
    # has a buy button), only its red X
    log.warning('Exit of the event dialog not found')
    popups.close_popup(game)
    return False
  game.device.tap(coords.potion_shop_enter_exit)
  time.sleep(LEAVE_DELAY_S)
  game.screen.capture()
  if is_inside(game):
    log.warning('Still inside the event after Exit')
    return False
  key_log.info('EVENT - Left an event entered by mistake')
  return True
