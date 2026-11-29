---
name: stripe-payments-webhooks
description: Production Stripe API integration with Checkout Sessions, Subscriptions, PaymentIntents, webhook signature verification, and idempotency
tags: [stripe, payments, webhooks, subscriptions, billing, fastapi, typescript]
tier: on-demand
version: 1.0.0
---

# Stripe Payments & Webhooks — Production Guide

## Install
```bash
pip install stripe fastapi uvicorn
# Node/TS: npm install stripe
```

## Checkout Session (Server-Side)
```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

def create_checkout_session(customer_email: str, price_id: str, user_id: str) -> str:
    session = stripe.checkout.Session.create(
        mode="subscription",  # or "payment" for one-time
        customer_email=customer_email,
        line_items=[{"price": price_id, "quantity": 1}],
        success_url="https://app.example.com/billing/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url="https://app.example.com/billing/cancel",
        metadata={"user_id": user_id},
        allow_promotion_codes=True,
        idempotency_key=f"checkout:{user_id}:{price_id}",
    )
    return session.url
```

## Webhook Verification (Critical — Never Trust Unverified Payloads)
```python
from fastapi import APIRouter, Request, HTTPException, Header
import stripe
import os

router = APIRouter()
WEBHOOK_SECRET = os.environ["STRIPE_WEBHOOK_SECRET"]

@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    payload = await request.body()  # Raw bytes required for HMAC verification
    if not stripe_signature:
        raise HTTPException(status_code=400, detail="Missing Stripe-Signature header")

    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=stripe_signature,
            secret=WEBHOOK_SECRET,
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    event_id = event["id"]
    event_type = event["type"]
    obj = event["data"]["object"]

    # Always deduplicate using event_id in DB/Redis before mutating state
    if event_type == "checkout.session.completed":
        user_id = obj.get("metadata", {}).get("user_id")
        customer_id = obj.get("customer")
        subscription_id = obj.get("subscription")
        # Grant entitlement in DB...
    elif event_type == "invoice.payment_failed":
        # Notify user / mark past_due...
        pass
    elif event_type == "customer.subscription.deleted":
        # Revoke access cleanly...
        pass

    return {"received": True, "event_id": event_id}
```

## Customer Portal & Subscription Cancel
```python
def create_billing_portal(customer_id: str) -> str:
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url="https://app.example.com/settings/billing",
    )
    return session.url
```

## Local Testing with Stripe CLI
```bash
stripe login
stripe listen --forward-to localhost:8000/webhooks/stripe
stripe trigger checkout.session.completed
```

## Production Checklist
- Always read **raw request body bytes** (never re-serialized JSON) for `construct_event`.
- Store processed `event["id"]` in DB/Redis to guarantee idempotent webhook handling.
- Never trust `success_url` query params alone to unlock paid features; always fulfill on verified webhooks.
- Use integer minor units (`amount=1999` for `$19.99 USD`, watch zero-decimal currencies like JPY/IDR).
