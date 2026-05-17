from celery import shared_task
from decouple import config
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from src.apps.common.utils import code_generate

from .models import Code, Users

confirm_code = config("CONFIRM", default="CDDDDD")


@shared_task
def send_html_email_task(to, user_id):
    try:
        user = Users.objects.get(id=user_id)
        code = code_generate()
        Code.objects.create(code=code, user=user)

        confirm = f"{confirm_code}"

        subject = "Verify Your Email"
        from_email = "bekmurodovshohruh0224@gmail.com"
        recipient_list = [to]
        text_content = "Verify your email to activate your account"

        html_content = render_to_string(
            "send_email.html",
            {
                "email": user.email,
                "code": code,
                "confirm": confirm,
            },
        )

        email = EmailMultiAlternatives(
            subject, text_content, from_email, recipient_list
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        print("Verification email sent!")

    except Users.DoesNotExist:
        print(f"User with ID {user_id} does not exist.")
    except Exception as e:
        print(f"Error sending verification email: {e}")


# -----------------------------------------------------------------------------
#  Housekeeping (Requirement R10) – hourly sweep of stale rate-limit Bloom
#  entries. The Bloom filter is counting, so we just decrement counters that
#  have been "blocked" but whose canonical token bucket has refilled.
# -----------------------------------------------------------------------------
@shared_task(name="src.apps.users.task.expire_stale_blocks")
def expire_stale_blocks() -> int:
    """Walk the IP block-list and forgive IPs whose token bucket is full again."""
    import logging
    from src.fromscratch.bloom_filter import CountingBloomFilter
    from src.fromscratch.token_bucket import TokenBucketRateLimiter

    log = logging.getLogger("lingup.security")
    bloom = CountingBloomFilter(name="ip_blocklist", capacity=100_000)
    bucket = TokenBucketRateLimiter(capacity=20, refill_rate=2.0, key_prefix="rl:w")

    cleared = 0
    # NB. A Bloom filter cannot be enumerated; we instead use the audit log
    # of recently-blocked IPs and re-check each one. In production this list
    # is bounded by the IP-block log volume, so the sweep is cheap.
    from src.apps.logs.models.log_entry import LogEntry
    recent = (
        LogEntry.objects.filter(message__contains="[RateLimit] denied ip=")
        .order_by("-timestamp")[:500]
    )
    seen: set[str] = set()
    for entry in recent:
        for token in entry.message.split():
            if token.startswith("ip="):
                ip = token.removeprefix("ip=")
                if ip in seen:
                    continue
                seen.add(ip)
                if bucket.peek(ip) >= 20 and ip in bloom:
                    bloom.remove(ip)
                    cleared += 1
    log.info("expire_stale_blocks cleared=%s", cleared)
    return cleared
