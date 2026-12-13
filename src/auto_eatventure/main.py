"""Start of the bot: connect to the phone, wait for the game, play."""

import logging

from auto_eatventure.actions import cloud_save, null_spot, start_dialogs
from auto_eatventure.actions.game import Game
from auto_eatventure.android.device import Device
from auto_eatventure import config, potion_orders
from auto_eatventure.game_loop import GameLoop
from auto_eatventure.logger import key_log, setup_logging
from auto_eatventure.coords import reference
from auto_eatventure.coords.scaled import ScaledCoords
from auto_eatventure.vision.screen import Screen
from auto_eatventure.vision.screen_history import ScreenHistory
from auto_eatventure.vision.templates import load_templates

log = logging.getLogger(__name__)


def run():
  """Run the bot until it is stopped."""
  setup_logging(config.LOG_LEVEL, config.LOG_FILE_LEVEL,
                config.LOG_MAX_MB, config.KEY_LOG_MAX_DAYS)
  log.info('START - Bot started')
  game = _connect()
  if cloud_save.is_requested():
    cloud_save.load(game)
  game.device.start_app()
  start_dialogs.wait_until_ready(game)
  key_log.info('START - Bot started')
  null_spot.place_below_top_bar(game)
  _log_features()
  GameLoop(game).run()


def _connect():
  """Connect to the phone and prepare everything for its resolution."""
  device = Device(config.DEVICE_SERIAL, config.FAST_INPUT_ENABLED)
  width, height = device.screen_size()
  log.info('Detected resolution: %dx%d (reference: %dx%d)',
           width, height,
           reference.REFERENCE_WIDTH, reference.REFERENCE_HEIGHT)
  coords = ScaledCoords(width, height)
  templates = load_templates(_template_scale(coords))
  history = None
  if config.SCREEN_HISTORY_MINUTES:
    history = ScreenHistory(config.SCREEN_HISTORY_MINUTES)
  screen = Screen(device, templates, history)
  return Game(device, screen, coords)


def _template_scale(coords):
  """Scale of the templates: the screen width's, unless
  TEMPLATE_SCALE_OVERRIDE is set."""
  override = config.TEMPLATE_SCALE_OVERRIDE
  if not override:
    log.info('Template scale: %.4f', coords.scale)
    return coords.scale
  try:
    scale = float(override)
  except ValueError:
    log.warning('Invalid TEMPLATE_SCALE_OVERRIDE=%r — ignored, using '
                'width-based scale %.4f', override, coords.scale)
    return coords.scale
  log.info('TEMPLATE_SCALE_OVERRIDE=%.4f — overriding auto-scale '
           '(was %.4f)', scale, coords.scale)
  return scale


def _log_features():
  features = (
    ('Popular Dish selection', config.POPULAR_DISH_ENABLED),
    ('Food Delivery', config.FOOD_DELIVERY_ENABLED),
    ('Helper invite', config.HELPER_INVITE_ENABLED),
    ('Collect Adventures', config.COLLECT_ADVENTURES_ENABLED),
    ('Potion Shop event', config.POTION_SHOP_ENABLED),
  )
  for name, enabled in features:
    log.info('%s: %s', name, 'enabled' if enabled else 'disabled')
  log.info('Gem limit per event: %d', config.GEM_LIMIT)
  log.info('Screenshots kept: last %d min', config.SCREEN_HISTORY_MINUTES)
  if config.POTION_SHOP_ENABLED:
    log.info('Potion Shop bottles (%s): %s',
             potion_orders.ORDERS_FILE,
             potion_orders.read_orders() or 'none')
