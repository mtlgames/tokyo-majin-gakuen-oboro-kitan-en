"""Smooth photo erasure must continue local color without rectangular seams."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from inpaint import DILATION, inpaint  # noqa: E402


def test_smooth_continues_gradient_without_seams():
    y, x = np.indices((64, 96))
    clean = np.stack((40 + x, 50 + y, 20 + x + y), axis=-1).astype(np.uint8)
    hole = np.zeros(clean.shape[:2], dtype=bool)
    hole[18:40, 27:62] = True
    src = clean.copy()
    src[hole] = (220, 0, 180)
    result = inpaint(src, hole, method='smooth')
    # A smooth affine background has an exact continuation; wrong-region
    # colors and mask-edge blocks both fail this full-image comparison.
    assert np.max(abs(result.astype(int) - clean.astype(int))) <= 1
    assert np.all(src[hole] == (220, 0, 180))


def test_smooth_excludes_portrait_and_preserves_outside():
    src = np.full((64, 96, 3), (30, 80, 110), dtype=np.uint8)
    hole = np.zeros(src.shape[:2], dtype=bool)
    hole[20:42, 28:62] = True
    forbid = np.zeros_like(hole)
    forbid[14:48, 15:29] = True  # touches the left side of the expanded hole
    src[forbid] = (255, 0, 0)
    src[hole] = (0, 0, 0)
    result = inpaint(src, hole, forbid, method='smooth')
    effective = ndi.distance_transform_edt(~hole) <= DILATION
    assert np.all(result[effective] == (30, 80, 110))
    assert np.array_equal(result[~effective], src[~effective])
    src[forbid] = (0, 255, 0)
    assert np.array_equal(inpaint(src, hole, forbid, method='smooth')[effective], result[effective])


@pytest.mark.parametrize('method', ['smooth', 'shift'])
def test_room_keeps_existing_black_in_palette(monkeypatch, method):
    """The room pipeline must not map a black fill to the next opaque color."""
    import struct
    from PIL import Image
    import bgtext

    # A source photo with black plus dark red, just like kyudo's left TIM.
    photo = dict(w=8, h=8, pix=bytes([0] + [1] * 127),
                 clut=(0, 0, 2, 1, struct.pack('<2H', 0, 1)))
    monkeypatch.setattr(bgtext, 'find', lambda key: photo)
    monkeypatch.setattr(bgtext, 'fill', lambda img, *args, **kwargs: Image.new('RGB', img.size))
    spec = {'screens': [], 'rooms': {'test': {'fill': method, 'pair': ['photo'],
                                            'grid': [[0, 0]], 'labels': []}}}
    result = bgtext.rooms(spec)
    assert len(result) == 1
    assert result[0][1] == bytes(128)


def test_shift_reconstructs_periodic_texture_and_ignores_exclusions():
    y, x = np.indices((64, 160))
    seats = 120 + 55 * np.cos(2 * np.pi * x / 16) * np.cos(2 * np.pi * y / 18)
    clean = np.stack((seats, seats + 10, seats - 10), axis=-1).round().astype(np.uint8)
    hole = np.zeros(clean.shape[:2], dtype=bool)
    hole[16:36, 92:112] = True
    effective = ndi.distance_transform_edt(~hole) <= DILATION
    forbid = np.zeros_like(hole)
    forbid[:, 0:40] = True
    src = clean.copy()
    src[hole] = (250, 0, 220)
    src[forbid] = (255, 0, 0)
    options = {'bands': [{'period': 16, 'max_dy': 0}]}
    result = inpaint(src, hole, forbid, method='shift', shift=options)
    assert np.max(abs(result[effective].astype(int) - clean[effective].astype(int))) <= 1
    assert np.array_equal(result[~effective], src[~effective])
    # Neither text nor portrait colors may enter scoring or donor gradients.
    src[hole] = (0, 255, 0)
    src[forbid] = (0, 0, 255)
    other = inpaint(src, hole, forbid, method='shift', shift=options)
    assert np.array_equal(result[effective], other[effective])


def test_shift_keeps_sloping_roof_edge_straight():
    y, x = np.indices((80, 160))
    wall = np.clip((y + x / 8 - 38) * 35 + 110, 0, 220).round().astype(np.uint8)
    clean = np.repeat(wall[:, :, None], 3, axis=2)
    hole = np.zeros(wall.shape, dtype=bool)
    hole[20:42, 96:116] = True
    src = clean.copy()
    src[hole] = (255, 0, 255)
    result = inpaint(src, hole, method='shift', shift={'bands': [{'slope': -0.125, 'max_dy': 0}]})
    assert np.max(abs(result.astype(int) - clean.astype(int))) <= 1


def test_shift_does_not_tint_matching_black_roof():
    y, x = np.indices((80, 160))
    clean = np.stack((120 + x // 3, 150 + x // 6, np.full_like(x, 170)), axis=-1).astype(np.uint8)
    clean[y < 35] = 0
    hole = np.zeros(y.shape, dtype=bool)
    hole[20:50, 70:94] = True
    src = clean.copy()
    src[hole] = 0
    result = inpaint(src, hole, method='shift', shift={'bands': [{'max_dy': 0}]})
    assert np.all(result[20:33, 70:94] == 0)
    assert result[40:48, 72:92].min() > 100


def test_shift_repairs_ink_on_portrait_without_cutting_its_outline():
    y, x = np.indices((64, 96))
    clean = np.full((64, 96, 3), (50, 25, 10), dtype=np.uint8)
    portrait = (x >= 48) & (y >= 20)
    clean[portrait] = np.repeat((180 - (x[portrait] - 48) * 2)[:, None], 3, axis=1)
    hole = np.zeros(y.shape, dtype=bool)
    hole[26:38, 38:58] = True
    src = clean.copy()
    src[28:35, 48:55] = 0  # glyph lies on the light shoulder, not just behind it
    options = {'bands': [{'max_dy': 0}]}
    baseline = inpaint(src, hole, portrait, method='shift', shift=options)
    options['foreground'] = [{
        'outline': [[48, 20], [95, 20], [95, 63], [48, 63]],
        'ink': [[48, 28], [54, 28], [54, 34], [48, 34]],
        'donor': [0, 16],
    }]
    result = inpaint(src, hole, portrait, method='shift', shift=options)
    assert np.max(abs(result[portrait].astype(int) - clean[portrait].astype(int))) <= 1
    assert np.array_equal(result[~portrait], baseline[~portrait])
