"""GameLoop: the endless loop deciding what the bot does next."""

import logging

from auto_eatventure import config
from auto_eatventure.actions import (
  adventures, boxes, events, food_delivery, helper_invite, levels,
  popular_dish, popups, potion_shop, start_dialogs, stations, upgrades)
from auto_eatventure.actions.stale import StaleWatch
from auto_eatventure.actions.start_dialogs import LateDialogWatch
from auto_eatventure.logger import key_log
from auto_eatventure.potion_shop_loop import PotionShopWatch
from auto_eatventure.timer import Timer

log = logging.getLogger(__name__)

# Every this many loops: popups closed, the next level checked (when
# there is no station to upgrade), boxes opened
POPUP_CHECK_LOOPS = 150
NEXT_LEVEL_CHECK_LOOPS = 10
BOX_CHECK_LOOPS = 2
# Unexpected errors in a row (no loop played without one between them)
# that are recovered from by bringing the game back; the next one ends
# the bot. E.g. the game crashed and the bot tapped the home screen.
RECOVERY_TRIES = 2


class GameLoop:
  """Plays the game: one screenshot per loop, then the first thing to
  do on it."""

  def __init__(self, game):
    self.game = game
    self.loops = 0
    self.stale = StaleWatch()
    self.late_dialogs = LateDialogWatch()
    # The first station icons of a level move the restaurant into place
    self.needs_reposition = True
    # The last loop scrolled an icon away from the right buttons; not
    # done twice in a row (a restaurant that cannot scroll that far)
    self.scrolled_from_right_buttons = False
    self.popular_dish_timer = Timer()
    # After a level change no dish can be selected until the first
    # stand is open, i.e. until the first station upgrade
    self.popular_dish_waits_for_upgrade = False
    self.food_delivery_timer = Timer()
    self.helper_invite_timer = Timer()
    self.adventures_timer = Timer()
    self.potion_shop = PotionShopWatch()

  def run(self):
    """Play until stopped; after an unexpected error the game is
    brought back (_recover()) up to RECOVERY_TRIES times in a row."""
    errors = 0
    while True:
      try:
        self.play_once()
        errors = 0
      except Exception:  # pylint: disable=broad-exception-caught
        errors += 1
        if errors > RECOVERY_TRIES:
          raise
        self._recover(errors)

  def _recover(self, errors):
    """After an unexpected error: log it, bring the game back to the
    foreground (started again when it crashed) and wait until it is
    playable."""
    log.exception('Unexpected error (%d of %d tries), bringing the game '
                  'back to the foreground', errors, RECOVERY_TRIES)
    key_log.error('ERROR - Unexpected error, recovering (%d/%d), see '
                  'autoplay.log', errors, RECOVERY_TRIES)
    self.game.device.start_app()
    start_dialogs.wait_until_ready(self.game)
    self.needs_reposition = True

  def play_once(self):
    """One loop: a new screenshot and the actions it calls for. An
    action that changes the screen a lot ends the loop early."""
    game = self.game
    self.loops += 1
    if self.stale.check(game):
      self._game_restarted()
      return

    if (config.POPULAR_DISH_ENABLED
        and not self.popular_dish_waits_for_upgrade
        and self.popular_dish_timer.is_due()
        and not self._in_potion_shop()):
      self._select_popular_dish()
    if (config.COLLECT_ADVENTURES_ENABLED and self.adventures_timer.is_due()
        and not self._in_potion_shop()):
      self._collect_adventures()

    game.screen.capture()
    if self.late_dialogs.close_dialogs(game):
      return
    if self._leave_other_event():
      return
    if config.POTION_SHOP_ENABLED and self._play_potion_shop():
      return
    if (config.FOOD_DELIVERY_ENABLED and self.food_delivery_timer.is_due()
        and self._accept_food_delivery()):
      return
    if (config.HELPER_INVITE_ENABLED and self.helper_invite_timer.is_due()
        and self._invite_helper()):
      return

    if self.loops % POPUP_CHECK_LOOPS == 0:
      popups.close_popup(game)
    upgrades.buy_if_available(game)
    if self.loops == 1 or self.loops % BOX_CHECK_LOOPS == 0:
      boxes.open_all(game)

    icons = stations.find_icons(game)
    if icons:
      self._upgrade_stations(icons)
    else:
      self._no_station_to_upgrade()

  def _game_restarted(self):
    """The game was restarted (stuck): its start dialogs may come late,
    the restaurant is moved into place again."""
    self.late_dialogs = LateDialogWatch()
    self.needs_reposition = True

  def _upgrade_stations(self, icons):
    # Before the reposition too: the search swipe that found the icons
    # would else be repeated in the next loop and move them away again
    self.stale.found_work()
    if self.needs_reposition:
      stations.reposition_after_new_level(self.game, icons)
      self.needs_reposition = False
      return
    if stations.scroll_if_icons_too_high(self.game, icons):
      return
    if self._scroll_from_right_buttons(icons):
      return
    stations.upgrade(self.game, icons)
    if self.popular_dish_waits_for_upgrade:
      self.popular_dish_waits_for_upgrade = False
      self.popular_dish_timer.reset()

  def _scroll_from_right_buttons(self, icons):
    """Returns True when the restaurant was scrolled."""
    if self.scrolled_from_right_buttons:
      self.scrolled_from_right_buttons = False
      return False
    self.scrolled_from_right_buttons = (
      stations.scroll_from_right_buttons(self.game, icons))
    return self.scrolled_from_right_buttons

  def _no_station_to_upgrade(self):
    self.stale.found_nothing()
    if (self.loops % NEXT_LEVEL_CHECK_LOOPS == 0
        and levels.go_to_next_level(self.game)):
      self.stale.reset()
      self.needs_reposition = True
      self.popular_dish_waits_for_upgrade = True

  def _select_popular_dish(self):
    selected = popular_dish.select(self.game)
    self.popular_dish_timer.postpone(
      popular_dish.COOLDOWN_S if selected else popular_dish.RETRY_S)

  def _collect_adventures(self):
    finished = adventures.collect(self.game)
    self.adventures_timer.postpone(
      adventures.INTERVAL_S if finished else adventures.RETRY_S)

  def _accept_food_delivery(self):
    """Returns True when a delivery was available (and tried)."""
    truck = food_delivery.find_truck(self.game)
    if truck is None:
      return False
    food_delivery.accept(self.game, truck)
    self.food_delivery_timer.postpone(food_delivery.PAUSE_S)
    return True

  def _in_potion_shop(self):
    """Whether the bot is inside the Potion Shop event (e.g. started in
    it): the city's buttons are not there, the event is played first."""
    if not config.POTION_SHOP_ENABLED:
      return False
    self.game.screen.capture()
    return potion_shop.is_inside(self.game)

  def _play_potion_shop(self):
    """Returns True when the bot was in the Potion Shop event (played
    until it left it): the restaurant is then found again."""
    if not self.potion_shop.play_if_due(self.game):
      return False
    self.stale.reset()
    self.needs_reposition = True
    return True

  def _leave_other_event(self):
    """Returns True when the bot was inside an event it does not play
    (e.g. Moon, entered by mistake) and left it: the restaurant is
    then found again."""
    game = self.game
    if not events.is_inside(game):
      return False
    if config.POTION_SHOP_ENABLED and potion_shop.is_available(game):
      return False
    if not events.leave(game):
      return False
    self.stale.reset()
    self.needs_reposition = True
    return True

  def _invite_helper(self):
    """Returns True when a helper was available (and tried)."""
    if not helper_invite.is_available(self.game):
      return False
    invited = helper_invite.invite(self.game)
    self.helper_invite_timer.postpone(
      helper_invite.PAUSE_S if invited else helper_invite.RETRY_S)
    return True
