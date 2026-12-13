from .models import Feature, RESOURCES


def compare(previous, target):
    """Compare grants and caps, independent of price, currency and billing cycle."""
    if previous is None:
        return "Activation", []
    if previous.pk == target.pk:
        return "Renewal", []
    gains, losses = [], []
    for key, label in Feature.choices:
        if key in target.features and key not in previous.features:
            gains.append("Add " + label)
        if key in previous.features and key not in target.features:
            losses.append("Remove " + label)
    for key in RESOURCES:
        before, after = previous.limits.get(key), target.limits.get(key)
        if before != after:
            group = gains if after is None or (before is not None and after > before) else losses
            group.append(f"{key.replace('_', ' ')} → {after if after is not None else 'unlimited'}")
    kind = "Plan change"
    if bool(gains) != bool(losses):
        kind = "Upgrade" if gains else "Downgrade"
    return kind, gains + losses
