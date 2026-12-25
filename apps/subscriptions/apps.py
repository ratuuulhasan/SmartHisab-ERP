from django.apps import AppConfig
from django.db.models.signals import post_save


class SubscriptionsConfig(AppConfig):
    name = "apps.subscriptions"

    def ready(self):
        from config.trace import FIELDS, saved

        for label in FIELDS:
            post_save.connect(saved, sender=label, dispatch_uid="operations." + label)
