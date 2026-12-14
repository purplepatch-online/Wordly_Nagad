from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from apps.subscription.models import Subscriptions
from apps.subscription.snap_events import send_snap_purchase_event
from apps.webhook.models import WebHook


class Command(BaseCommand):
    help = "Send a bounded batch of recent first-successful-payment events to Snapchat CAPI only."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)

    def handle(self, *args, **options):
        limit = options["limit"]
        if limit < 1 or limit > 100:
            raise CommandError("--limit must be between 1 and 100")

        earlier_success = WebHook.objects.filter(
            subscriptionId=OuterRef("subscriptionId"),
            paymentStatus="SUCCEEDED_PAYMENT",
        ).filter(
            Q(timeStamp__lt=OuterRef("timeStamp"))
            | Q(timeStamp=OuterRef("timeStamp"), pk__lt=OuterRef("pk"))
        )

        eligible = WebHook.objects.filter(
            paymentStatus="SUCCEEDED_PAYMENT",
            paymentId__isnull=False,
            snapEventSent=False,
            timeStamp__gte=timezone.now() - timedelta(days=6),
        ).annotate(
            has_earlier_success=Exists(earlier_success),
        ).filter(
            has_earlier_success=False,
        ).order_by("-id")

        lock_options = {}
        if connection.features.has_select_for_update_skip_locked:
            lock_options["skip_locked"] = True

        sent = 0
        failed = 0
        missing_subscription = 0
        # Keep the DB row locks while sending so overlapping command runs cannot
        # submit the same event concurrently. Snap event_id is stable for retries.
        with transaction.atomic():
            webhooks = list(eligible.select_for_update(**lock_options)[:limit])
            subscriptions = {
                sub.SubscriptionID: sub
                for sub in Subscriptions.objects.filter(
                    SubscriptionID__in=[item.subscriptionId for item in webhooks]
                )
            }

            for item in webhooks:
                sub = subscriptions.get(item.subscriptionId)
                if not sub:
                    missing_subscription += 1
                    continue
                if send_snap_purchase_event(sub, item):
                    sent += 1
                else:
                    failed += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Snap CAPI batch complete: sent={sent}, failed={failed}, "
                f"missing_subscription={missing_subscription}, selected={len(webhooks)}"
            )
        )
