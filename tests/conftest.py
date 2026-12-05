import pytest
from apps.subscriptions.models import Edition, Feature, Package, PlatformSettings


@pytest.fixture
def configured_trial(db):
    edition = Edition.objects.create(package=Package.objects.create(name="Acceptance"), revision=1,
                                     features=Feature.values, trial_days=7, grace_days=2)
    PlatformSettings.objects.create(pk=1, trial=edition)
    return edition
