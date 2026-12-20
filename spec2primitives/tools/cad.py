"""CAD files: reading a part's size from its STL file.

Common to every agent and part of none. stl_bounds() reads a binary STL file,
the form every CAD file of NIST Task Board #1 has: 80 bytes of heading, the
number of triangles, then 50 bytes for each triangle.
"""

import struct
from pathlib import Path


def stl_bounds(path):
    """Return the lowest and the highest corner of the part, each as [x, y, z] in the file's own unit."""
    data = Path(path).read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + 50 * count:
        raise ValueError(f"{path} is not a binary STL file")
    low, high = [float("inf")] * 3, [float("-inf")] * 3
    # Of each triangle: skip its normal (12 bytes), take its three corners (9 numbers), skip its last 2 bytes.
    for corners in struct.iter_unpack("<12x9f2x", data[84:]):
        for axis in range(3):
            low[axis] = min(low[axis], *corners[axis::3])
            high[axis] = max(high[axis], *corners[axis::3])
    return low, high
