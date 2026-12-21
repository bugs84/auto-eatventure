"""Food Delivery: accepting an order, mainly for a quest; the receipt
of a completed order is claimed before."""

import logging
import time

from auto_eatventure.actions import popups
from auto_eatventure.coords.geometry import Point

log = logging.getLogger(__name__)

# Availability is checked on the loop screenshot (cheap). After any
# attempt the checks pause, so a failure that leaves the truck
# available can't make the bot tap it in a tight loop. A delivery and
# its cooldown take longer than the pause anyway.
PAUSE_S = 60

# Time for the Food Delivery dialog to open / close
DIALOG_DELAY_S = 1.5
ACCEPT_THRESHOLD = 0.9
CLAIM_THRESHOLD = 0.9


def find_truck(game):
  """The truck button's Point when a delivery is available (black
  truck, no counter / countdown), else None."""
  truck = game.screen.find_exact(
    'food_delivery_available', game.coords.food_delivery_roi)
  if truck is None:
    return None
  return Point(game.coords.side_button_tap_x, truck.center.y)


def accept(game, truck):
  """Open Food Delivery, claim the receipt of the completed order and
  accept the first order that needs no ad.

  The dialog closes by itself after Accept. Returns True when the
  order was accepted.
  """
  game.device.tap(truck)
  time.sleep(DIALOG_DELAY_S)
  game.screen.capture()
  _claim_receipt(game)
  button = _find_accept(game)
  if button is None:
    log.info('Food Delivery dialog not found')
    popups.close_popup(game)
    return False
  game.device.tap(button.center)
  time.sleep(DIALOG_DELAY_S)
  game.screen.capture()
  if _find_accept(game) is not None:
    log.info('Food Delivery dialog still open after Accept')
    popups.close_popup(game)
    return False
  log.info('Food Delivery accepted')
  return True


def _claim_receipt(game):
  """Tap Claim of "Order completed!", when shown: it covers the first
  order until the receipt of the last delivery is claimed (dialog
  with the receipt counter only)."""
  button = game.screen.find('food_delivery_claim',
                            game.coords.food_delivery_claim_roi,
                            CLAIM_THRESHOLD)
  if button is None:
    return
  game.device.tap(button.center)
  time.sleep(DIALOG_DELAY_S)
  game.screen.capture()
  log.info('Food Delivery receipt claimed')


def _find_accept(game):
  """Accept button of the first order that has a plain one, or None.

  A VIP order (gems) has only an Accept for an ad, beside the place of
  the plain one: it is passed over. The orders' height in the dialog
  differs (see food_delivery_accept_rois).
  """
  for region in game.coords.food_delivery_accept_rois:
    button = game.screen.find('food_delivery_accept', region,
                              ACCEPT_THRESHOLD)
    if button is not None:
      return button
  return None
