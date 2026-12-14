"""Template images: the catalog, loading and resizing to the phone."""

import os
from typing import NamedTuple

import cv2

TEMPLATES_DIR = 'matching_screenshots'

# File names (without .png) in TEMPLATES_DIR used by the bot
TEMPLATE_NAMES = (
  'adventure_pirates_dialog_key',
  'adventure_pirates_key',
  'adventure_zeus_dialog_key',
  'adventure_zeus_key',
  'box',
  'box2',
  'chest_icon',
  'cloud_save_close_game',
  'cloud_save_title',
  'cloud_save_use_cloud',
  'fly_next_city_icon',
  'food_delivery_accept',
  'food_delivery_available',
  'food_delivery_claim',
  'go_next_level_icon',
  'helper_available',
  'helper_invite',
  'offline_earnings',
  'open_button',
  'popular_dish_select',
  'popular_dish_start',
  'popular_dish_stop',
  'potion_shop_addictive',
  'potion_shop_barrel',
  'potion_shop_bottle',
  'potion_shop_brew',
  'potion_shop_brew_max',
  'potion_shop_button',
  'potion_shop_cellar',
  'potion_shop_claim',
  'potion_shop_crate',
  'potion_shop_crate_shadow',
  'potion_shop_divine',
  'potion_shop_double',
  'potion_shop_enter',
  'potion_shop_exit',
  'potion_shop_golden',
  'potion_shop_greedy',
  'potion_shop_instant',
  'potion_shop_landmark',
  'potion_shop_locked',
  'potion_shop_locked_cellar',
  'potion_shop_max',
  'potion_shop_perfect',
  'potion_shop_sizzle',
  'potion_shop_skull',
  'potion_shop_slots_full',
  'potion_shop_swift',
  'potion_shop_telepathic',
  'potion_shop_upgrade_bat',
  'potion_shop_upgrade_beetle',
  'potion_shop_upgrade_customer',
  'potion_shop_upgrade_djinn',
  'potion_shop_upgrade_dragon',
  'potion_shop_upgrade_frog',
  'potion_shop_upgrade_mermaid',
  'potion_shop_upgrade_mushrooms',
  'potion_shop_upgrade_spider',
  'potion_shop_upgrade_unicorn',
  'potion_shop_upgrade_water',
  'popup_close_cross',
  'race_claim',
  'race_ended_title',
  'settings',
  'welcome_city_okay',
)


class Template(NamedTuple):
  """A template image in the color spaces it is matched in."""
  bgr: object
  hsv: object

  @property
  def height(self):
    return self.bgr.shape[0]

  @property
  def width(self):
    return self.bgr.shape[1]


def load_templates(scale):
  """Load all templates of TEMPLATE_NAMES, resized by the scale.

  The templates were cut from screenshots at the reference
  resolution. Returns {name: Template}.
  """
  return {
    name: load_template(
      os.path.join(TEMPLATES_DIR, f'{name}.png'), scale)
    for name in TEMPLATE_NAMES}


def load_template(path, scale):
  """Load one template image, resized by the scale (the game scales
  its UI by the screen width, in both directions)."""
  bgr = cv2.imread(path)
  if bgr is None:
    raise FileNotFoundError(f'Template not found or unreadable: {path}')
  bgr = _resize(bgr, scale)
  return Template(bgr, cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV))


def _resize(image, scale):
  height, width = image.shape[:2]
  target_width = max(1, round(width * scale))
  target_height = max(1, round(height * scale))
  if (target_width, target_height) == (width, height):
    return image
  interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
  return cv2.resize(image, (target_width, target_height),
                    interpolation=interpolation)
