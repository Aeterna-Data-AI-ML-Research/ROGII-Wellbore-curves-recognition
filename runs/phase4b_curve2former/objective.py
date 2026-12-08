"""Hungarian match loss + GT-masked pairwise query repulsion for Curve2Former v2.

Training localization uses global expected column sum_x x * softmax_x(Z).
Local +/-3-bin soft-argmax lives only in decode.local_x at inference.
"""
import torch
from torch.nn import functional as F
from scipy.optimize import linear_sum_assignment

# Repulsion: unmatched vs matched, masked within <=4 native px of any other GT.
REPULSION_WEIGHT = 0.15
REPULSION_WARMUP_STEPS = 300
GT_CLEARANCE_PX = 4.0  # native px; half-res columns use /2


def local_x(z):
    """Inference-only local soft-argmax. Do not use in training losses."""
    peak = z.argmax(-1)
    offsets = torch.arange(-3, 4, device=z.device)
    index = peak[..., None] + offsets
    valid = (index >= 0) & (index < z.shape[-1])
    safe = index.clamp(0, z.shape[-1] - 1)
    weight = z.gather(-1, safe).float().masked_fill(~valid, -torch.inf).softmax(-1)
    return (weight * safe).sum(-1)


def masked_columns(z, zone):
    return torch.where(
        zone.any(-1)[:, None],
        z.masked_fill(~zone, -torch.inf),
        torch.zeros((), dtype=z.dtype, device=z.device),
    )


def no_other_gt_mask(rows, zone, clearance_bins: float):
    """True where a half-res column is NOT within clearance of any OTHER active GT curve.

    Shape: (n_gt, H, W) — for each GT curve, columns safe for repulsion against that GT's owner.
    """
    h, w = zone.shape
    columns = torch.arange(w, device=rows.device, dtype=torch.float32)
    active = rows.isfinite()
    # truth in half-res column units (native x / 2)
    truth = rows.nan_to_num() / 2
    n = len(rows)
    safe = zone[None].expand(n, -1, -1).clone()
    if n <= 1:
        return safe
    for i in range(n):
        others = []
        for j in range(n):
            if i == j:
                continue
            for y in torch.where(active[j])[0].tolist():
                others.append((y, float(truth[j, y])))
        if not others:
            continue
        # Mark columns near any other GT as unsafe for repulsion involving curve i's match.
        ban = torch.zeros_like(zone)
        for y, x in others:
            ban[y] |= (columns - x).abs() <= clearance_bins
        safe[i] = safe[i] & ~ban
    return safe


def _safe_softmax(logits):
    """Softmax that stays finite when a row is all -inf / NaN (MPS edge cases)."""
    logits = logits.float()
    finite = torch.isfinite(logits)
    if not finite.any():
        return torch.zeros_like(logits)
    # Replace non-finite with a large negative so softmax is defined.
    safe = torch.where(finite, logits, torch.full_like(logits, -1e4))
    # If an entire row is non-finite, zero it after softmax.
    row_ok = finite.any(dim=-1, keepdim=True)
    out = safe.softmax(-1)
    return torch.where(row_ok, out, torch.zeros_like(out))


def pairwise_repulsion(z, matched_qi, unmatched_qi, zone, gt_safe_for_matched, weight: float):
    """Penalize column-distribution overlap between unmatched and matched queries.

    Matched reference is detached. Empty support / no pairs → 0.
    Avoids materializing Q×Q×H×W by iterating unmatched×matched pairs on active rows only.
    """
    if weight <= 0 or not len(unmatched_qi) or not len(matched_qi):
        return z.sum() * 0
    spatial = masked_columns(z, zone).float()
    losses = []
    active_rows = zone.any(-1)
    if not active_rows.any():
        return z.sum() * 0
    for ui in unmatched_qi.tolist():
        pu = _safe_softmax(spatial[ui])
        for mi, gi in zip(matched_qi.tolist(), range(len(matched_qi))):
            # gi indexes into matched assignment order; use per-GT safe mask when available
            pm = _safe_softmax(spatial[mi].detach())
            if gt_safe_for_matched is not None and gi < len(gt_safe_for_matched):
                mask = gt_safe_for_matched[gi] & zone
            else:
                mask = zone
            if not mask.any():
                continue
            # Bhattacharyya-style overlap on masked rows: sum_y sum_x sqrt(pu*pm) * mask
            row = (pu * pm).clamp_min(0).sqrt() * mask
            denom = mask.sum().clamp_min(1)
            val = row.sum() / denom
            if torch.isfinite(val):
                losses.append(val)
    if not losses:
        return z.sum() * 0
    return weight * torch.stack(losses).mean()


def match_loss(cls, vis, z, rows, zone, *, repulsion_weight: float = 0.0):
    h, w = zone.shape
    assert len(rows) <= len(cls)
    columns = torch.arange(w, device=z.device, dtype=torch.float32)
    with torch.no_grad():
        native = z.softmax(-1)
        support = (native * zone).sum(-1)
        vis_prob = vis.float().sigmoid()
        inside = (support * vis_prob).sum(-1) / vis_prob.sum(-1).clamp_min(1e-8) >= .5
    spatial = masked_columns(z, zone)
    active = rows.isfinite()
    truth = rows.nan_to_num() / 2
    observed = zone.any(-1)[None, None, :] & (active[None] | (support[:, None] >= .5))
    logits = vis.float()[:, None, :].expand(-1, len(rows), -1)
    binary = active.float()[None].expand_as(logits)
    bce = (F.binary_cross_entropy_with_logits(logits, binary, reduction='none') * observed).sum(-1) / observed.sum(-1).clamp_min(1)
    prob = logits.sigmoid() * observed
    dice = 1 - (2 * (prob * binary).sum(-1) + 1) / ((prob + binary * observed).sum(-1) + 1)
    with torch.no_grad():
        expected = spatial.softmax(-1).float() @ columns
        dist = ((expected[:, None] - truth).abs() * active).sum(-1) / active.sum(-1).clamp_min(1) / w
        cost = -cls.float().sigmoid()[:, None] + bce + dice + 4 * dist
        qi, ti = linear_sum_assignment(cost.cpu().numpy())
    qi = torch.as_tensor(qi, device=z.device)
    ti = torch.as_tensor(ti, device=z.device)
    labels = torch.zeros_like(cls)
    labels[qi] = 1
    # Unmatched truth table (Phase 4A): weight 0.15 if inside zone, else 0.
    weight = torch.where(labels > 0, 1., inside.float() * .15)
    loss = (F.binary_cross_entropy_with_logits(cls.float(), labels.float(), reduction='none') * weight).sum() / weight.sum().clamp_min(1)
    if not len(qi):
        return loss
    loss = loss + (bce[qi, ti] + dice[qi, ti]).mean()
    owner, y = torch.where(active[ti])
    if len(y):
        # Keep only rows that have zone support (avoids all-masked log_softmax NaNs).
        keep = zone[y].any(-1)
        owner, y = owner[keep], y[keep]
    if len(y):
        line = spatial[qi[owner], y].float()
        target = truth[ti[owner], y]
        # σ = 0.75 half-res bins = 1.5 native px
        gaussian = torch.exp(-.5 * ((columns - target[:, None]) / .75).square()) * zone[y]
        gaussian = gaussian / gaussian.sum(-1, keepdim=True).clamp_min(1e-12)
        logp = torch.log(_safe_softmax(line).clamp_min(1e-12)).masked_fill(~zone[y], 0)
        ce = -(gaussian * logp).sum(-1).mean()
        # L_x_l1 on GLOBAL expected column (training); not local soft-argmax
        loc = _safe_softmax(line) @ columns
        loss = loss + ce + F.smooth_l1_loss(loc, target) / w
    # Pairwise repulsion: unmatched in-zone vs matched, GT-clearance masked
    unmatched = torch.where(labels == 0)[0]
    unmatched = unmatched[inside[unmatched]]
    clearance = GT_CLEARANCE_PX / 2.0  # half-res bins
    gt_safe = no_other_gt_mask(rows, zone, clearance)
    # Map matched assignment order ti -> safe mask for that GT
    matched_safe = gt_safe[ti] if len(ti) else None
    loss = loss + pairwise_repulsion(z, qi, unmatched, zone, matched_safe, repulsion_weight)
    if not torch.isfinite(loss):
        # Last-resort: cls-only term (zeros break the nan graph cleanly).
        cls_term = (F.binary_cross_entropy_with_logits(cls.float(), labels.float(), reduction='none') * weight).sum() / weight.sum().clamp_min(1)
        loss = torch.zeros((), device=cls.device, dtype=torch.float32) + cls_term
    return loss


def total_loss(layers, aux, targets, zones, *, step: int = 10**9):
    # Warmup 0 → REPULSION_WEIGHT over REPULSION_WARMUP_STEPS
    if step >= REPULSION_WARMUP_STEPS:
        rw = REPULSION_WEIGHT
    else:
        rw = REPULSION_WEIGHT * (step / max(1, REPULSION_WARMUP_STEPS))
    losses = []
    for cls, vis, z, _ in layers:
        stride = zones.shape[1] // z.shape[2]
        losses.append(torch.stack([
            match_loss(cls[i], vis[i], z[i], rows[:, ::stride], zones[i, ::stride], repulsion_weight=rw)
            for i, rows in enumerate(targets)
        ]).mean())
    dense = torch.zeros_like(aux, dtype=torch.float32)
    for i, rows in enumerate(targets):
        curve, y = torch.where(rows.isfinite())
        dense[i, y, (rows[curve, y] / 2).round().long().clamp(0, aux.shape[-1] - 1)] = 1
    pred = aux.float()[zones]
    truth = dense[zones]
    dense_loss = aux.sum() * 0 if not len(pred) else (
        F.binary_cross_entropy_with_logits(pred, truth)
        + 1 - (2 * (pred.sigmoid() * truth).sum() + 1) / ((pred.sigmoid() + truth).sum() + 1)
    )
    return torch.stack(losses).mean() + .25 * dense_loss
