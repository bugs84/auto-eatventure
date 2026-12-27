"""Food boxes dropped on the restaurant."""

import logging
import random
import time

from auto_eatventure.actions import helper_ad

log = logging.getLogger(__name__)

BOX_THRESHOLD = 0.7


def open_all(game):
  """Tap the visible boxes.

  There are two box looks; the second is searched only when the first
  is not found.
  """
  boxes = (game.screen.find_all('box', BOX_THRESHOLD)
           or game.screen.find_all('box2', BOX_THRESHOLD))
  for box in _without_ad_risk(game, boxes):
    if not helper_ad.may_touch(game, box):
      continue
    log.info('Opening box')
    game.device.tap(box)
    time.sleep(0.2)


def _without_ad_risk(game, boxes):
  """The boxes to tap by one screenshot: of those on the place of an
  ad button only one, before the others.

  The Investor (a visitor with a sparkling hat) stands behind a box: the
  tap opens his offer, the next tap 0.2 s later hit its ad button (LG,
  4 ads in December 2026). The boxes left out are tapped by the next
  screenshots, at random as he may hide one of them for minutes.
  """
  risky = [box for box in boxes if helper_ad.is_on_ad_button(game, box)]
  others = [box for box in boxes if box not in risky]
  return random.sample(risky, min(1, len(risky))) + others
