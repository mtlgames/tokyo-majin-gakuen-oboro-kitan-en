"""Source-only exemplar/PatchMatch inpainting (numpy, Pillow, scipy), written by Codex for the room backgrounds'
baked labels (bgtext.rooms): inpaint(original, hole, forbid=None, seed=218). The original is the only texture
source; forbid keeps portraits / logos out of background donors. Explicit shift
foreground repairs use only the annotated portrait's own clean texture.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import spsolve


DILATION = 2
SEED = 218


def _valid_sources(forbidden, radius):
    valid = ~ndi.maximum_filter(forbidden, size=2 * radius + 1)
    valid[:radius] = valid[-radius:] = False
    valid[:, :radius] = valid[:, -radius:] = False
    return valid


def priority_fill(original, mask, forbidden, radius=8, tensor=None, guide=None):
    """Criminisi-style edge-priority fill from wholly original 17x17 patches."""
    src = original.astype(np.float32)
    h, w = mask.shape
    valid = _valid_sources(forbidden, radius)
    sy, sx = np.nonzero(valid)
    steps = np.linspace(-radius, radius, 7).round().astype(int)
    oy, ox = np.meshgrid(steps, steps, indexing='ij')
    oy, ox = oy.ravel(), ox.ravel()
    features = src[sy[:, None] + oy, sx[:, None] + ox]
    feature_means = features.mean(axis=1)
    filled = src.copy()
    unknown = mask.copy()
    confidence = (~unknown).astype(np.float32)
    provenance_y, provenance_x = np.indices(mask.shape, dtype=np.int32)
    filled[unknown] = 0
    count = 0
    while unknown.any():
        known = ~unknown
        frontier = unknown & ndi.binary_dilation(known)
        local_confidence = ndi.uniform_filter(confidence, 2 * radius + 1)
        # Gradients computed only across known pixels, never across a hole.
        gray = filled.mean(axis=2)
        gy, gx = np.gradient(gray)
        safe = ndi.binary_erosion(known, iterations=2)
        gx *= safe
        gy *= safe
        gxhi = ndi.maximum_filter(gx, size=2 * radius + 1)
        gxlo = ndi.minimum_filter(gx, size=2 * radius + 1)
        gyhi = ndi.maximum_filter(gy, size=2 * radius + 1)
        gylo = ndi.minimum_filter(gy, size=2 * radius + 1)
        ix = np.where(abs(gxhi) > abs(gxlo), gxhi, gxlo)
        iy = np.where(abs(gyhi) > abs(gylo), gyhi, gylo)
        ny, nx = np.gradient(ndi.gaussian_filter(unknown.astype(np.float32), 1.0))
        norm = np.maximum(np.hypot(nx, ny), 1e-6)
        data_term = abs(ix * ny - iy * nx) / norm / 255.0
        priority = local_confidence * (0.005 + data_term)
        priority[~frontier] = -1
        y, x = np.unravel_index(priority.argmax(), priority.shape)
        y0, y1 = y - radius, y + radius + 1
        x0, x1 = x - radius, x + radius + 1
        patch_known = known[y0:y1, x0:x1]
        sample_known = known[y + oy, x + ox]
        # A sparse shortlist keeps exhaustive local search inexpensive.
        candidates = np.flatnonzero((np.abs(sy - y) <= 145) & (np.abs(sx - x) <= 145))
        if len(candidates) < 50:
            candidates = np.arange(len(sy))
        target = filled[y + oy, x + ox]
        delta = features[candidates][:, sample_known] - target[sample_known]
        scores = np.mean(delta * delta, axis=(1, 2))
        scores += ((sy[candidates] - y) ** 2 + (sx[candidates] - x) ** 2) * 0.004
        if tensor is not None:
            dx, dy = sx[candidates] - x, sy[candidates] - y
            scores += 0.35 * (tensor[y, x, 0] * dx ** 2 +
                             2 * tensor[y, x, 1] * dx * dy + tensor[y, x, 2] * dy ** 2)
        if guide is not None:
            guide_mean = guide[y + oy, x + ox].mean(axis=0)
            scores += 2.0 * np.mean((feature_means[candidates] - guide_mean) ** 2, axis=1)
        shortlist = candidates[np.argpartition(scores, min(48, len(scores) - 1))[:48]]
        qy, qx = np.nonzero(patch_known)
        donor = src[sy[shortlist, None] + qy - radius,
                    sx[shortlist, None] + qx - radius]
        target_full = filled[y0:y1, x0:x1][patch_known]
        diff = donor - target_full
        exact = np.mean(diff * diff, axis=(1, 2))
        exact += ((sy[shortlist] - y) ** 2 + (sx[shortlist] - x) ** 2) * 0.004
        if tensor is not None:
            dx, dy = sx[shortlist] - x, sy[shortlist] - y
            exact += 0.35 * (tensor[y, x, 0] * dx ** 2 +
                            2 * tensor[y, x, 1] * dx * dy + tensor[y, x, 2] * dy ** 2)
        if guide is not None:
            exact += 2.0 * np.mean((feature_means[shortlist] - guide_mean) ** 2, axis=1)
        selected = shortlist[exact.argmin()]
        assert valid[sy[selected], sx[selected]], 'Forbidden priority donor patch'
        donor_patch = src[sy[selected] - radius:sy[selected] + radius + 1,
                         sx[selected] - radius:sx[selected] + radius + 1]
        missing = ~patch_known
        filled[y0:y1, x0:x1][missing] = donor_patch[missing]
        yy, xx = np.indices(missing.shape)
        provenance_y[y0:y1, x0:x1][missing] = (yy + sy[selected] - radius)[missing]
        provenance_x[y0:y1, x0:x1][missing] = (xx + sx[selected] - radius)[missing]
        confidence[y0:y1, x0:x1][missing] = local_confidence[y, x]
        unknown[y0:y1, x0:x1] = False
        count += 1
    assert not forbidden[provenance_y[mask], provenance_x[mask]].any()
    return filled, provenance_y, provenance_x


def resize_rgb(a, shape):
    return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 255))).resize(
        (shape[1], shape[0]), Image.Resampling.BILINEAR), dtype=np.float32)


def coherent_vote(original, filled, hole, forbidden, field_y, field_x, active, radius=4):
    """Vote on donor displacement, rather than averaging unrelated photo pixels."""
    h, w = hole.shape
    yy, xx = np.indices(hole.shape)
    labels = ((field_y - yy + h) * (2 * w) + field_x - xx + w).astype(np.int32)
    labels[~active] = -1
    padded = np.pad(labels, radius, constant_values=-1)
    windows = np.lib.stride_tricks.sliding_window_view(padded, (2 * radius + 1,) * 2)
    ty, tx = np.nonzero(hole)
    votes = np.sort(windows[ty, tx].reshape(len(ty), -1), axis=1)
    lengths = np.ones(len(ty), dtype=np.int16)
    best_lengths = np.zeros(len(ty), dtype=np.int16)
    chosen = labels[ty, tx].copy()
    for k in range(votes.shape[1]):
        if k:
            lengths = np.where(votes[:, k] == votes[:, k - 1], lengths + 1, 1)
        better = (lengths > best_lengths) & (votes[:, k] >= 0)
        chosen[better] = votes[better, k]
        best_lengths[better] = lengths[better]
    donor_y = ty + chosen // (2 * w) - h
    donor_x = tx + chosen % (2 * w) - w
    assert not forbidden[donor_y, donor_x].any(), 'Forbidden final donor pixel'
    result = original.astype(np.float32).copy()
    result[ty, tx] = original[donor_y, donor_x]
    chosen_map = np.full(hole.shape, -1, dtype=np.int32)
    chosen_map[ty, tx] = chosen
    edge = np.zeros(hole.shape, dtype=bool)
    edge[1:] |= chosen_map[1:] != chosen_map[:-1]
    edge[:-1] |= chosen_map[1:] != chosen_map[:-1]
    edge[:, 1:] |= chosen_map[:, 1:] != chosen_map[:, :-1]
    edge[:, :-1] |= chosen_map[:, 1:] != chosen_map[:, :-1]
    edge &= hole
    # A single-pixel seam treatment keeps the interiors as original photo pixels.
    result[edge] = result[edge] * 0.7 + filled[edge] * 0.3
    return np.uint8(np.clip(np.rint(result), 0, 255))


def synthesize(original, hole, forbidden, seed, priority_radius=8, smooth=False):
    rng = np.random.default_rng(seed)
    tensor = _structure_tensor(original, forbidden) if smooth else None
    guide = _photo_guide(original, forbidden) if smooth else None
    previous, initial_y, initial_x = priority_fill(original, hole, forbidden, priority_radius, tensor, guide)
    full_h, full_w = hole.shape
    for scale, radius, rounds in ((1.0, min(4, priority_radius), 8),):
        h, w = round(full_h * scale), round(full_w * scale)
        src = resize_rgb(original, (h, w))
        # Max pooling prevents even partly covered text from entering sources.
        factor = round(1 / scale)
        mask = hole.reshape(h, factor, w, factor).any(axis=(1, 3))
        valid = _valid_sources(forbidden, radius)
        sy, sx = np.nonzero(valid)
        if len(sy) == 0:
            raise RuntimeError('No wholly clean exemplar patches')
        nearest = ndi.distance_transform_edt(~valid, return_distances=False,
                                             return_indices=True)
        active = ndi.maximum_filter(mask, size=2 * radius + 1)
        active[:radius] = active[-radius:] = False
        active[:, :radius] = active[:, -radius:] = False
        ty, tx = np.nonzero(active)
        n = len(ty)
        filled = previous.copy()
        fy, fx = nearest[:, initial_y[ty, tx], initial_x[ty, tx]].copy()
        filled[~mask] = src[~mask]
        # Sparse 5x5 matching footprint, dense 7x7/9x9 reconstruction.
        steps = sorted(set(np.linspace(-radius, radius, 5).round().astype(int)))
        oy, ox = np.meshgrid(steps, steps, indexing='ij')
        oy, ox = oy.ravel(), ox.ravel()
        target_y = ty[:, None] + oy
        target_x = tx[:, None] + ox
        source_features = np.lib.stride_tricks.sliding_window_view(
            np.pad(src, ((radius, radius), (radius, radius), (0, 0)), mode='edge'),
            (2 * radius + 1, 2 * radius + 1), axis=(0, 1))
        # Contiguous flattened dictionary makes candidate lookup inexpensive.
        features = np.ascontiguousarray(
            source_features[:, :, :, oy + radius, ox + radius].transpose(0, 1, 3, 2)
        ).reshape(h * w, len(oy), 3)
        confidence = np.where(mask[target_y, target_x], 0.65, 1.0).astype(np.float32)
        denom = 3 * confidence.sum(axis=1)
        expected_texture = filled[target_y, target_x].mean(axis=2).std(axis=1)
        source_texture = features.mean(axis=2).std(axis=1)
        feature_means = features.mean(axis=1) if smooth else None
        guide_means = guide[target_y, target_x].mean(axis=1) if smooth else None

        def cost(cy, cx, target):
            delta = features[cy * w + cx] - target
            error = np.einsum('nfc,nfc,nf->n', delta, delta, confidence,
                              optimize=False) / denom
            # Gentle local-source preference, expressed in full-size pixels.
            error += ((cy - ty) ** 2 + (cx - tx) ** 2) * (0.004 / scale ** 2)
            if tensor is not None:
                dx, dy = cx - tx, cy - ty
                error += 0.35 * (tensor[ty, tx, 0] * dx ** 2 +
                                 2 * tensor[ty, tx, 1] * dx * dy + tensor[ty, tx, 2] * dy ** 2)
            if guide is not None:
                error += 2.0 * np.mean((feature_means[cy * w + cx] - guide_means) ** 2, axis=1)
            # Stop self-reinforcing averaging from replacing buildings by flat ground.
            error += 2.0 * np.maximum(0, expected_texture * 0.9 -
                                     source_texture[cy * w + cx]) ** 2
            return np.where(valid[cy, cx], error, np.inf)

        field_y = np.zeros((h, w), dtype=np.int32)
        field_x = field_y.copy()
        active_index = np.full((h, w), -1, dtype=np.int32)
        active_index[ty, tx] = np.arange(n)
        neighbors = []
        for jump in (1, 4, 12):
            for dy, dx in ((0, jump), (0, -jump), (jump, 0), (-jump, 0)):
                yy, xx = ty + dy, tx + dx
                inside = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
                idx = active_index[np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)]
                use = inside & (idx >= 0)
                neighbors.append((idx.clip(0), use, dy, dx))

        for iteration in range(rounds):
            target = filled[target_y, target_x]
            best = cost(fy, fx, target)

            def consider(cy, cx):
                nonlocal fy, fx, best
                cy = np.clip(cy, radius, h - radius - 1)
                cx = np.clip(cx, radius, w - radius - 1)
                scores = cost(cy, cx, target)
                improved = scores < best
                fy[improved] = cy[improved]
                fx[improved] = cx[improved]
                best[improved] = scores[improved]

            for sweep in range(2):
                for idx, use, dy, dx in neighbors[::1 if sweep == 0 else -1]:
                    cy, cx = fy[idx] - dy, fx[idx] - dx
                    cy = np.where(use, cy, fy)
                    cx = np.where(use, cx, fx)
                    consider(cy, cx)
                # Global proposals plus logarithmically shrinking local search.
                random_indices = rng.integers(0, len(sy), n)
                consider(sy[random_indices], sx[random_indices])
                window = max(4, round(100 * scale))
                while window >= 1:
                    cy = np.clip(fy + rng.integers(-window, window + 1, n), 0, h - 1)
                    cx = np.clip(fx + rng.integers(-window, window + 1, n), 0, w - 1)
                    cy, cx = nearest[:, cy, cx]
                    consider(cy, cx)
                    window //= 2

            # Robust patch voting favors well matched overlapping exemplars.
            assert valid[fy, fx].all(), 'Forbidden PatchMatch donor patch'
            weight = 1.0 / np.maximum(best, 40.0) ** 2.5
            weight /= np.maximum(weight.mean(), 1e-12)
            accum = np.zeros((h * w, 3), dtype=np.float32)
            weights = np.zeros(h * w, dtype=np.float32)
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    destinations = (ty + dy) * w + tx + dx
                    ww = weight * np.exp(-0.5 * (dy * dy + dx * dx) / radius ** 2)
                    # Destinations are unique within each offset.
                    accum[destinations] += src[fy + dy, fx + dx] * ww[:, None]
                    weights[destinations] += ww
            voted = (accum / np.maximum(weights[:, None], 1e-12)).reshape(h, w, 3)
            filled[mask] = voted[mask]
            filled[~mask] = src[~mask]
        field_y[ty, tx], field_x[ty, tx] = fy, fx
        assert valid[fy, fx].all(), 'A source patch overlaps excluded content'
        previous = filled
    if smooth:
        photo = _blend_photo(original, voted, hole, forbidden)
        linear, reliability = _linear_photo_inpaint(original, hole, forbidden, True)
        alpha = np.minimum(1, reliability * 2)[hole, None]
        photo[hole] = np.uint8(np.clip(np.rint(photo[hole] * (1 - alpha) +
                                             linear[hole] * alpha), 0, 255))
        return photo
    return coherent_vote(original, previous, hole, forbidden, field_y, field_x, active, radius)


def _background_detail(original, excluded):
    clean = ~ndi.maximum_filter(excluded, size=9)
    if clean.sum() < 100:
        return float('inf')
    gray = original.astype(np.float32).mean(axis=2)
    return float(abs(gray - ndi.gaussian_filter(gray, 1.0))[clean].mean())


def _structure_tensor(original, excluded):
    gray = original.astype(np.float64).mean(2)
    gy, gx = np.gradient(gray)
    clean = ndi.binary_erosion(~excluded, iterations=2)
    gx *= clean
    gy *= clean
    xx = ndi.gaussian_filter(gx * gx, 12)
    xy = ndi.gaussian_filter(gx * gy, 12)
    yy = ndi.gaussian_filter(gy * gy, 12)
    denom = np.maximum(xx + yy, 1e-6)
    return np.stack((xx / denom, xy / denom, yy / denom), axis=-1)


def _photo_guide(original, excluded):
    known = (~excluded).astype(np.float64)
    weights = ndi.gaussian_filter(known, 6)
    colors = ndi.gaussian_filter(original.astype(np.float64) * known[:, :, None], (6, 6, 0))
    guide = colors / np.maximum(weights[:, :, None], 1e-12)
    nearest = ndi.distance_transform_edt(excluded, return_distances=False, return_indices=True)
    empty = weights < 1e-6
    guide[empty] = original[nearest[0, empty], nearest[1, empty]]
    guide[~excluded] = original[~excluded]
    return guide


def _blend_photo(original, guide, hole, forbidden, gradient_weight=1.0, anchor_weight=0.01,
                 horizontal_weight=1.0):
    """Match donor gradients to permitted photographic boundary colors."""
    y, x = np.nonzero(hole)
    n = len(y)
    ids = np.full(hole.shape, -1, dtype=np.int32)
    ids[y, x] = np.arange(n)
    # A weak source-only anchor also makes holes wholly inside a forbidden
    # region well posed when no photographic boundary is directly adjacent.
    diagonal = np.full(n, anchor_weight)
    rhs = guide[y, x].astype(np.float64) * anchor_weight
    rows, cols, entries = [], [], []
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        weight = horizontal_weight if dx else 1.0
        yy, xx = y + dy, x + dx
        inside = (yy >= 0) & (yy < hole.shape[0]) & (xx >= 0) & (xx < hole.shape[1])
        yy, xx = np.clip(yy, 0, hole.shape[0] - 1), np.clip(xx, 0, hole.shape[1] - 1)
        allowed = inside & (hole[yy, xx] | ~forbidden[yy, xx])
        diagonal[allowed] += weight
        rhs[allowed] += weight * gradient_weight * (guide[y[allowed], x[allowed]] - guide[yy[allowed], xx[allowed]])
        unknown = allowed & hole[yy, xx]
        rows.extend(np.flatnonzero(unknown))
        cols.extend(ids[yy[unknown], xx[unknown]])
        entries.extend(np.full(unknown.sum(), -weight))
        known = allowed & ~hole[yy, xx]
        assert not forbidden[yy[known], xx[known]].any()
        rhs[known] += weight * original[yy[known], xx[known]]
    rows.extend(np.arange(n))
    cols.extend(np.arange(n))
    entries.extend(diagonal)
    system = sparse.coo_matrix((entries, (rows, cols)), shape=(n, n)).tocsc()
    solved = spsolve(system, rhs)
    out = original.copy()
    out[hole] = np.uint8(np.clip(np.rint(solved), 0, 255))
    return out


def _linear_photo_inpaint(original, effective, excluded, return_reliability=False):
    """Blend nearest row/column photo anchors, preferring consistent colors.

    No portrait values enter the anchors or the final small blur: forbidden
    pixels in that working canvas are first replaced by photo-only estimates.
    """
    estimates, confidences, reliabilities = [], [], []
    for transpose in (False, True):
        src = original.transpose(1, 0, 2) if transpose else original
        clean = (~excluded).T if transpose else ~excluded
        estimate = np.zeros(src.shape, dtype=np.float64)
        confidence = np.zeros(clean.shape, dtype=np.float64)
        reliability = np.zeros(clean.shape, dtype=np.float64)
        xx = np.arange(src.shape[1])
        for y in range(src.shape[0]):
            anchors = np.flatnonzero(clean[y])
            if not len(anchors):
                continue
            left = anchors[np.maximum(0, np.searchsorted(anchors, xx, side='right') - 1)]
            right = anchors[np.minimum(len(anchors) - 1, np.searchsorted(anchors, xx))]
            assert clean[y, left].all() and clean[y, right].all()
            a, b = src[y, left].astype(float), src[y, right].astype(float)
            mix = np.clip((xx - left) / np.maximum(right - left, 1), 0, 1)
            estimate[y] = a * (1 - mix[:, None]) + b * mix[:, None]
            difference = np.sqrt(np.mean((a - b) ** 2, axis=1))
            distance = np.maximum(abs(xx - left), abs(xx - right))
            confidence[y] = 1 / ((8 + difference) ** 2 * np.maximum(distance, 1))
            reliability[y] = (12 / (12 + difference)) ** 2
            reliability[y, (xx < anchors[0]) | (xx > anchors[-1])] *= 0.15
        if transpose:
            estimate = estimate.transpose(1, 0, 2)
            confidence = confidence.T
            reliability = reliability.T
        estimates.append(estimate)
        confidences.append(confidence)
        reliabilities.append(reliability)
    den = confidences[0] + confidences[1]
    fill = (estimates[0] * confidences[0][:, :, None] +
            estimates[1] * confidences[1][:, :, None]) / np.maximum(den[:, :, None], 1e-20)
    empty = den == 0
    if empty.any():
        nearest = ndi.distance_transform_edt(excluded, return_distances=False, return_indices=True)
        fill[empty] = original[nearest[0, empty], nearest[1, empty]]
    canvas = original.astype(float)
    canvas[excluded] = fill[excluded]
    fill = ndi.gaussian_filter(canvas, (2.0, 2.0, 0))
    out = original.copy()
    out[effective] = np.uint8(np.clip(np.rint(fill[effective]), 0, 255))
    reliability = (reliabilities[0] * confidences[0] + reliabilities[1] * confidences[1]) / np.maximum(den, 1e-20)
    return (out, reliability) if return_reliability else out


def shift_fill(original, hole, excluded, options, trace=None):
    """Transfer coherent same-band texture, then match its boundary colors.

    Each connected hole is split at configured scene bands. Donor translations
    must cover the whole fragment plus its gradient stencil with clean source
    pixels. Score on a known surrounding ring, with optional row perspective
    and repeating-pattern period. No generated pixels ever become donors.
    """
    src = original.astype(np.float64)
    height, width = hole.shape
    guide = src.copy()
    field_y, field_x = np.indices(hole.shape)
    bands = options.get('bands', [{}])
    assigned = np.zeros_like(hole)
    for band in bands:
        lo, hi = band.get('rows', [0, height])
        region = hole.copy()
        region[:lo] = False
        region[hi:] = False
        if (assigned & region).any():
            raise ValueError('Shift bands must not overlap within the hole')
        labels, count = ndi.label(region)
        pending = [labels == label for label in range(1, count + 1)]
        while pending:
            target = pending.pop(0)
            # Include one pixel beyond the target for donor gradients at seams.
            support = ndi.binary_dilation(target)
            sy, sx = np.nonzero(support)
            ring = ndi.binary_dilation(target, iterations=4) & ~excluded
            ry, rx = np.nonzero(ring)
            best = None
            max_dx = band.get('max_dx', 120)
            for dx in range(-max_dx, max_dx + 1):
                center_dy = round(band.get('slope', 0) * dx)
                drift = band.get('max_dy', 3)
                for dy in range(center_dy - drift, center_dy + drift + 1):
                    yy, xx = sy + dy, sx + dx
                    xmin, xmax = band.get('source_x', [0, width])
                    if (yy.min() < 0 or yy.max() >= height or xx.min() < 0 or xx.max() >= width
                            or xx.min() < xmin or xx.max() >= xmax
                            or excluded[yy, xx].any()):
                        continue
                    qy, qx = ry + dy, rx + dx
                    valid = (qy >= 0) & (qy < height) & (qx >= 0) & (qx < width)
                    valid[valid] &= ~excluded[qy[valid], qx[valid]]
                    if valid.sum() < max(8, len(ry) * 0.6):
                        continue
                    delta = src[qy[valid], qx[valid]] - src[ry[valid], rx[valid]]
                    # Allow a constant color correction but penalize both its
                    # size and mismatched structure. Poisson handles the offset.
                    mean = delta.mean(0)
                    score = np.mean((delta - mean) ** 2) + 0.3 * np.mean(mean ** 2)
                    score += 0.001 * dx ** 2 + 3 * (dy - center_dy) ** 2
                    period = band.get('period', 0)
                    if period:
                        phase = abs(dx / period - round(dx / period))
                        score += 500 * phase ** 2
                    if best is None or score < best[0]:
                        best = score, dy, dx
            if best is None:
                y, x = np.nonzero(target)
                if x.max() - x.min() < 8:
                    raise ValueError(f'No clean shift donor for band {lo}:{hi}, x={x.min()}:{x.max()}')
                # A portrait can leave only a narrow clean same-row corridor.
                # Split across it rather than reaching into a different band.
                left = target.copy()
                left[:, (x.min() + x.max()) // 2 + 1:] = False
                pending[:0] = [left, target & ~left]
                continue
            score, dy, dx = best
            y, x = np.nonzero(target)
            guide[y, x] = src[y + dy, x + dx]
            field_y[y, x], field_x[y, x] = y + dy, x + dx
            assigned |= target
            if trace is not None:
                trace.append(dict(rows=[lo, hi], box=[int(x.min()), int(y.min()), int(x.max()) + 1,
                                                     int(y.max()) + 1], dx=dx, dy=dy, score=round(score, 2)))
    if not np.array_equal(assigned, hole):
        raise ValueError('Shift bands must cover the whole hole')
    # Extend each selected patch's true gradients across the hole boundary;
    # guide=original outside would instead encode the pasted color seam.
    # When both the original and its clean donor are exactly black, keep that
    # flat region fixed. Tiny Poisson color drift there quantizes to visible
    # red/green pixels in the room's CLUT (the black roof above the sky).
    black = hole & (original == 0).all(2) & (guide == 0).all(2)
    active = hole & ~black
    result = (original.copy() if not active.any() else
              _blend_shift(src, guide, active, excluded & ~black, field_y, field_x))
    return _restore_foreground(original, result, hole, options.get('foreground', []))


def _restore_foreground(original, result, hole, regions):
    """Restore mask padding on a portrait; repair actual ink from its own texture.

    Explicit foreground outlines are separate from background donor exclusions.
    Only ink inside that outline and the effective hole is reconstructed. The
    rest of the portrait is restored exactly; the background solve is unchanged.
    """
    height, width = hole.shape

    def polygon(points):
        mask = Image.new('L', (width, height))
        ImageDraw.Draw(mask).polygon([tuple(p) for p in points], fill=255)
        return np.array(mask) > 0

    for region in regions:
        foreground = polygon(region['outline'])
        result[foreground & hole] = original[foreground & hole]
        ink = polygon(region['ink']) & foreground & hole
        if not ink.any():
            continue
        dx, dy = region['donor']
        y, x = np.nonzero(ndi.binary_dilation(ink))
        sy, sx = y + dy, x + dx
        if (sy.min() < 0 or sy.max() >= height or sx.min() < 0 or sx.max() >= width
                or hole[sy, sx].any()):
            raise ValueError('Foreground donor stencil must be in bounds and free of label holes')
        fy, fx = np.indices(hole.shape)
        y, x = np.nonzero(ink)
        if not foreground[y + dy, x + dx].all():
            raise ValueError('Foreground repair donors must stay on the portrait')
        fy[ink], fx[ink] = y + dy, x + dx
        guide = original.astype(float)
        guide[ink] = original[y + dy, x + dx]
        # Only intact portrait colors anchor this solve, never the background.
        repaired = _blend_shift(original.astype(float), guide, ink, ~foreground, fy, fx)
        result[ink] = repaired[ink]
    return result


def _blend_shift(original, guide, hole, excluded, field_y, field_x):
    y, x = np.nonzero(hole)
    ids = np.full(hole.shape, -1, dtype=np.int32)
    ids[y, x] = np.arange(len(y))
    diagonal = np.full(len(y), 0.001)
    rhs = guide[y, x] * 0.001
    rows, cols, values = [], [], []
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        yy, xx = y + dy, x + dx
        inside = (yy >= 0) & (yy < hole.shape[0]) & (xx >= 0) & (xx < hole.shape[1])
        yy, xx = np.clip(yy, 0, hole.shape[0] - 1), np.clip(xx, 0, hole.shape[1] - 1)
        allowed = inside & (hole[yy, xx] | ~excluded[yy, xx])
        diagonal[allowed] += 1
        donor_y, donor_x = field_y[y, x], field_x[y, x]
        gradient = original[donor_y, donor_x] - original[
            np.clip(donor_y + dy, 0, hole.shape[0] - 1), np.clip(donor_x + dx, 0, hole.shape[1] - 1)]
        # Average the two transported gradients where different patches meet.
        neighbor = hole[yy, xx]
        ny, nx = field_y[yy[neighbor], xx[neighbor]], field_x[yy[neighbor], xx[neighbor]]
        gradient[neighbor] = (gradient[neighbor] + original[ny - dy, nx - dx] - original[ny, nx]) / 2
        rhs[allowed] += gradient[allowed]
        unknown = allowed & neighbor
        rows.extend(np.flatnonzero(unknown))
        cols.extend(ids[yy[unknown], xx[unknown]])
        values.extend(-np.ones(unknown.sum()))
        known = allowed & ~neighbor
        rhs[known] += original[yy[known], xx[known]]
    rows.extend(np.arange(len(y)))
    cols.extend(np.arange(len(y)))
    values.extend(diagonal)
    system = sparse.coo_matrix((values, (rows, cols)), shape=(len(y), len(y))).tocsc()
    out = original.astype(np.uint8)
    out[hole] = np.uint8(np.clip(np.rint(spsolve(system, rhs)), 0, 255))
    return out


def inpaint(original: np.ndarray, hole: np.ndarray,
            forbid: np.ndarray | None = None, seed=218, method='patch', shift=None) -> np.ndarray:
    """Deterministic source-only inpainting; inputs are never modified.

    original: uint8 HxWx3 RGB image.
    hole: boolean HxW pixels to erase, expanded here by Euclidean distance <=2.
    forbid: optional boolean HxW extra source exclusions. It does not expand
        the editable area, and may overlap hole. Every complete donor patch,
        including pixels used by seam blending, avoids both exclusions.
    seed: passed to a local numpy Generator; global RNG state is untouched.
    method: 'patch' (default), 'smooth', or 'shift'. Smooth uses anisotropic harmonic
        interpolation (horizontal weight 8, vertical 1), matching boundary
        colors without donor texture or row/column switching. Intended for
        blurry room photos with horizontal bands.
    shift: options for 'shift': scene bands with rows [start, end), optional
        source_x limits, horizontal period, perspective slope (dy/dx), and
        max_dx/max_dy search bounds. Transfers original texture with clean
        gradient stencils, then Poisson-blends its gradients at the boundary.
        Optional foreground regions restore intact portrait pixels in the hole;
        each has outline/ink polygons and a clean portrait donor [dx, dy].

    With method='patch', detailed backgrounds use exemplar/PatchMatch.
    Out-of-focus backgrounds add photographic direction/color guidance,
    gradient blending, and reliable row/column interpolation. Selection uses
    only the high-frequency detail of permitted background pixels. All
    background texture, interpolation and blending sources exclude forbidden pixels.

    Returns uint8 HxWx3, byte-identical outside the expanded hole. Raises
    ValueError when no permitted source exists (a whole patch for 'patch'). This function
    has no image-specific coordinates, file I/O, or console output.
    """
    original = np.asarray(original)
    hole = np.asarray(hole)
    if method not in ('patch', 'smooth', 'shift'):
        raise ValueError(f'Unknown inpaint method: {method}')
    if original.dtype != np.uint8 or original.ndim != 3 or original.shape[2] != 3:
        raise ValueError('original must be a uint8 HxWx3 array')
    if min(original.shape[:2]) < 1 or hole.shape != original.shape[:2] or hole.dtype != bool:
        raise ValueError('hole must be a boolean HxW array matching original')
    if forbid is None:
        forbid = np.zeros(hole.shape, dtype=bool)
    else:
        forbid = np.asarray(forbid)
        if forbid.shape != hole.shape or forbid.dtype != bool:
            raise ValueError('forbid must be a boolean HxW array matching hole')
    if not hole.any():
        return original.copy()
    effective = ndi.distance_transform_edt(~hole) <= DILATION
    excluded = effective | forbid
    if excluded.all():
        raise ValueError('No permitted source pixels remain')
    if method == 'shift':
        return shift_fill(original, effective, excluded, shift or {})
    if method == 'smooth':
        # Preserve the photo's horizontal bands instead of diffusing a bright
        # lower edge upward into a dark band. A tiny photo-only anchor keeps
        # holes wholly inside forbid well posed without tinting interiors.
        return _blend_photo(original, _photo_guide(original, excluded), effective, excluded,
                            gradient_weight=0.0, anchor_weight=1e-6, horizontal_weight=8.0)
    smooth = _background_detail(original, excluded) < 4.5
    # Only border-touching targets need a working margin. Padding is never
    # eligible as source, and is discarded before returning the result.
    edge = np.zeros(hole.shape, dtype=bool)
    edge[:8] = edge[-8:] = True
    edge[:, :8] = edge[:, -8:] = True
    pad = 8 if (effective & edge).any() else 0
    if pad:
        work = np.pad(original, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
        work_hole = np.pad(effective, pad, constant_values=False)
        work_excluded = np.pad(excluded, pad, constant_values=True)
    else:
        work, work_hole, work_excluded = original, effective, excluded
    radius = next((r for r in (8, 6, 4, 2, 1)
                   if _valid_sources(work_excluded, r).any()), None)
    if radius is None:
        raise ValueError('No wholly permitted 3x3 source patch exists')
    result = synthesize(work, work_hole, work_excluded, seed, radius, smooth)
    if pad:
        result = result[pad:-pad, pad:-pad].copy()
    result[~effective] = original[~effective]
    assert np.array_equal(result[~effective], original[~effective])
    return result
