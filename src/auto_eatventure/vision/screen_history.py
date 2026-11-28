"""ScreenHistory: the screenshots of the last minutes, for the analysis
of a stuck game.

Every screenshot is saved small (JPEG) to logs/recent_screens/, named
by its time like the lines of autoplay.log; the ones older than
`minutes` are deleted. When the game is stuck, keep() moves them aside
(logs/stuck_<time>_screens/) and deletes the oldest of those folders.
"""

import glob
import logging
import os
import shutil
import time
from datetime import datetime

import cv2

from auto_eatventure.logger import LOG_DIR

log = logging.getLogger(__name__)

RECENT_DIR = os.path.join(LOG_DIR, 'recent_screens')
# Half the size and JPEG: ~100 KB a screenshot, still readable
SCALE = 0.5
JPEG_QUALITY = 60
# Old screenshots are deleted once in this many seconds
CLEAN_EVERY_S = 60
# Folders of kept screenshots (one per stuck game, ~100 MB each)
KEPT_FOLDERS = 5


class ScreenHistory:
  """Screenshots of the last `minutes` on the disk."""

  def __init__(self, minutes):
    self._max_age_s = minutes * 60
    self._cleaned_at = 0
    os.makedirs(RECENT_DIR, exist_ok=True)

  def add(self, bgr):
    """Save the screenshot, delete the ones that are too old."""
    small = cv2.resize(bgr, None, fx=SCALE, fy=SCALE,
                       interpolation=cv2.INTER_AREA)
    name = datetime.now().strftime('%Y-%m-%d_%H%M%S_%f')[:-3]
    cv2.imwrite(os.path.join(RECENT_DIR, f'{name}.jpg'), small,
                [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    if time.time() - self._cleaned_at > CLEAN_EVERY_S:
      self._clean()

  def keep(self):
    """Move the screenshots aside (the newest KEPT_FOLDERS folders are
    kept). Returns the folder."""
    folder = os.path.join(
      LOG_DIR, f'stuck_{time.strftime("%Y-%m-%d_%H%M%S")}_screens')
    os.rename(RECENT_DIR, folder)
    os.makedirs(RECENT_DIR, exist_ok=True)
    kept = sorted(glob.glob(os.path.join(LOG_DIR, 'stuck_*_screens')))
    for old in kept[:-KEPT_FOLDERS]:
      shutil.rmtree(old, ignore_errors=True)
    return folder

  def _clean(self):
    self._cleaned_at = time.time()
    oldest = self._cleaned_at - self._max_age_s
    for path in glob.glob(os.path.join(RECENT_DIR, '*.jpg')):
      if os.path.getmtime(path) < oldest:
        os.remove(path)
