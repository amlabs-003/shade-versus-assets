"""Open a master or a frame for measuring, refusing the one input that silently poisons every number.

These masters are transparent PNGs. Flatten one to RGB and the transparent background becomes ink: the
largest connected component turns into the whole frame, the figure mask's bottom band spans the full
width, and a body axis lands on the frame centre. That happened on soul_reaper's attachment pair, where
a straight RGB conversion put the body axis at x 511.5 on a 1024 px frame and the handedness measure
then read every draw as ambiguous. Nothing in the numbers says the input was wrong.

So this refuses a source with no alpha channel instead of measuring it. A caller that has already
flattened the image on purpose keeps its own path; a caller that measures does not.
"""
import sys

import numpy as np
from PIL import Image


def open_rgba(path):
    """The image as an int array with its own alpha, or SystemExit naming the file and the reason."""
    im = Image.open(path)
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    if not has_alpha:
        raise SystemExit(
            "imgload: %s has no alpha channel (mode %s). These sheets are transparent PNGs, and a "
            "flattened one measures its background as ink: the figure mask becomes the frame and any "
            "axis taken from it lands on the frame centre. Re-save the source with its alpha channel, "
            "or flatten it deliberately in the caller and say so." % (path, im.mode))
    a = np.array(im.convert("RGBA")).astype(int)
    if (a[:, :, 3] == 255).all():
        sys.stderr.write(
            "imgload: WARNING %s has an alpha channel but no transparent pixel. Every pixel is opaque, "
            "which is what a flattened sheet looks like after conversion. Measuring it anyway, because "
            "the channel is present.\n" % path)
    return a
