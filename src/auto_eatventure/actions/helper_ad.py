"""The helper's ad button "+4 min": never touched blindly.

A helper walks around the restaurant while it works. A tap that hits it
opens its dialog (name, "+N% All Profit", red X) with the ad button
"+4 min" in the middle of the screen's lower half. Boxes and stations
are tapped by one screenshot, so the next tap aimed at that place hit
the button and started an ad (LG, 2026-11-30).

So while a helper is here, the bot looks before a touch of the button's
area: a new screenshot, a dialog on it is closed and the touch skipped.
"""

import logging
import time

from auto_eatventure.actions import popups
from auto_eatventure.vision import colors

log = logging.getLogger(__name__)

# Least share of the countdown line under the helper button in the
# countdown's color: ~0.3 with a countdown, 0 without (grey cooldown,
# nothing when a helper can be invited)
COUNTDOWN_MIN_RATIO = 0.05
# Time for the helper's dialog to open after the tap that hit the helper
DIALOG_DELAY_S = 0.5


def may_touch(game, point):
  """False when a touch of the point could start the ad: the helper's
  dialog was open (it is closed now). A new screenshot is taken only for
  a point on the ad button while a helper is here."""
  if not is_on_ad_button(game, point) or not _is_helper_here(game):
    return True
  time.sleep(DIALOG_DELAY_S)
  game.screen.capture()
  if not popups.is_screen_dimmed(game):
    return True
  log.info('A dialog is open before a touch of the helper\'s ad button '
           'at (%d, %d), the touch is skipped', *point)
  popups.close_popup(game)
  return False


def is_on_ad_button(game, point):
  """The place of the ad button in the helper's and the Investor's
  dialog."""
  area = game.coords.helper_ad_button_area
  return (area.left <= point.x < area.right
          and area.top <= point.y < area.bottom)


def _is_helper_here(game):
  """The helper button shows a countdown: green while the helper works,
  blue (with an ad icon) while it waits for the ad before it leaves."""
  return game.screen.color_ratio(
    game.coords.helper_countdown_roi,
    colors.GREEN + colors.HELPER_AD_BLUE) >= COUNTDOWN_MIN_RATIO
