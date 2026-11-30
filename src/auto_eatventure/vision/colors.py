"""HSV color ranges of the game and how much of an image they cover."""

import cv2
import numpy as np

# Red of the badges and of the X (close) buttons of dialogs. Red wraps
# around hue 180, hence two ranges.
RED = [((0, 120, 150), (8, 255, 255)),
       ((172, 120, 150), (180, 255, 255))]
# Green of the Potion Shop event coin and of its rewards' checks
GREEN = [((35, 120, 120), (85, 255, 255))]
# Blue of the helper button's countdown while it offers an ad
HELPER_AD_BLUE = [((90, 100, 120), (125, 255, 255))]


def color_ratio(image_hsv, ranges):
  """Share (0-1) of pixels inside any of the (lower, upper) HSV
  ranges."""
  mask = _mask(image_hsv, ranges)
  return np.count_nonzero(mask) / mask.size


def color_center(image_hsv, ranges, min_ratio):
  """(x, y) in the middle of the pixels inside the HSV ranges (their
  median), None when their share is below min_ratio."""
  mask = _mask(image_hsv, ranges)
  ys, xs = np.nonzero(mask)
  if not mask.size or len(ys) / mask.size < min_ratio:
    return None
  return int(np.median(xs)), int(np.median(ys))


def _mask(image_hsv, ranges):
  mask = np.zeros(image_hsv.shape[:2], np.uint8)
  for lower, upper in ranges:
    mask |= cv2.inRange(image_hsv, np.array(lower), np.array(upper))
  return mask
