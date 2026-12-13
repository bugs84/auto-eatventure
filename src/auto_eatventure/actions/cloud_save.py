"""Cloud save: the progress played on another phone is loaded at the
bot's start, when asked for by the request file."""

import logging
import os
import time

from auto_eatventure.actions import popups
from auto_eatventure.logger import key_log

log = logging.getLogger(__name__)

# The cloud save is loaded when this file exists (project root); it is
# deleted when done, so the next start plays on as usual
REQUEST_FILE = 'use_cloud_save'
# "Cloud Save found!" comes when the server answers: seconds after the
# first start dialog was closed, once ~7 min after the game's start
DIALOG_TIMEOUT_S = 600
DIALOG_CHECK_S = 3
# "Restart required!" follows Use Cloud at once
RESTART_DIALOG_TIMEOUT_S = 20
# Delay before tapping, so the dialog finishes its pop-in animation
BUTTON_TAP_DELAY_S = 1
RESTART_PAUSE_S = 3
# The red "Use Local" button beside it scores ~0.6
USE_CLOUD_THRESHOLD = 0.9


def is_requested():
  """Whether the cloud save is to be loaded at this start."""
  return os.path.exists(REQUEST_FILE)


def load(game):
  """Restart the game, pick "Use Cloud" in "Cloud Save found!" and
  close the game by "Restart required!"; it is to be started again.

  Without the dialog (nothing newer in the cloud) the local progress
  stays. An error (the request stays, for the next start) when the
  cloud save can't be loaded.
  """
  log.info('Cloud save requested: restarting the game')
  game.device.close_app()
  time.sleep(RESTART_PAUSE_S)
  game.device.start_app()
  if _use_cloud(game):
    _close_game(game)
    key_log.info('CLOUD SAVE - Loaded, game restarted')
  else:
    log.warning('"Cloud Save found!" not shown within %d s, playing '
                'the local progress', DIALOG_TIMEOUT_S)
    key_log.warning('WARNING - No cloud save offered')
  os.remove(REQUEST_FILE)


def _use_cloud(game):
  """Wait for "Cloud Save found!", closing the start dialogs before
  it, and tap "Use Cloud". Returns False when it didn't come."""
  deadline = time.monotonic() + DIALOG_TIMEOUT_S
  while time.monotonic() < deadline:
    game.screen.capture()
    if _is_dialog_shown(game):
      _tap_use_cloud(game)
      return True
    # The dialog is looked for first: its "Use Local" must not be
    # taken for a red X
    if game.screen.has('offline_earnings'):
      game.device.tap(game.coords.close_offline_earnings)
    else:
      popups.close_popup(game)
    time.sleep(DIALOG_CHECK_S)
  return False


def _tap_use_cloud(game):
  time.sleep(BUTTON_TAP_DELAY_S)
  game.screen.capture()
  button = game.screen.find(
    'cloud_save_use_cloud', threshold=USE_CLOUD_THRESHOLD)
  if button is None:
    # An older game than the one that saved shows "Update your game
    # to load this progress!" instead of the button
    key_log.error('ERROR - Cloud save not loadable (game update?)')
    raise RuntimeError('"Cloud Save found!" without the Use Cloud '
                       'button: the game may need an update')
  log.info('Cloud Save found: tapping Use Cloud')
  game.device.tap(button.center)


def _close_game(game):
  """Tap "Close Game" of "Restart required!"; the game is then closed
  in any case."""
  deadline = time.monotonic() + RESTART_DIALOG_TIMEOUT_S
  while True:
    time.sleep(BUTTON_TAP_DELAY_S)
    game.screen.capture()
    button = game.screen.find('cloud_save_close_game')
    if button is not None:
      time.sleep(BUTTON_TAP_DELAY_S)
      game.device.tap(button.center)
      break
    if time.monotonic() >= deadline:
      if _is_dialog_shown(game):
        raise RuntimeError(
          '"Cloud Save found!" still shown after Use Cloud')
      log.warning('Close Game button not found within %d s, tapping '
                  'it blindly', RESTART_DIALOG_TIMEOUT_S)
      game.device.tap(game.coords.cloud_save_close_game_button)
      break
  time.sleep(RESTART_PAUSE_S)
  game.device.close_app()
  time.sleep(RESTART_PAUSE_S)


def _is_dialog_shown(game):
  return game.screen.has('cloud_save_title')
