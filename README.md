# eBay Marketplace Account Deletion Webhook on Vercel

## 1. Deploy once

Deploy this directory to Vercel. Vercel detects `main.py` and deploys it as
a Python/FastAPI Function.

After the first production deployment, copy the stable production domain:

    https://YOUR-PROJECT.vercel.app

The callback endpoint will be:

    https://YOUR-PROJECT.vercel.app/webhooks/ebay/account-deletion

Do not use a temporary Preview Deployment URL.

## 2. Generate a verification token

Use a 32–80 character token containing only letters, numbers, `_`, and `-`.

Example command:

    python -c "import secrets,string; a=string.ascii_letters+string.digits+'_-'; print(''.join(secrets.choice(a) for _ in range(64)))"

## 3. Add Vercel environment variables

In Vercel:

    Project > Settings > Environment Variables

Add both variables to Production:

    EBAY_VERIFICATION_TOKEN
    EBAY_DELETION_ENDPOINT

Set `EBAY_DELETION_ENDPOINT` to the exact callback URL, including protocol
and path, with no trailing slash:

    https://YOUR-PROJECT.vercel.app/webhooks/ebay/account-deletion

Redeploy after adding or changing environment variables.

## 4. Test

Health check:

    https://YOUR-PROJECT.vercel.app/

Challenge test:

    https://YOUR-PROJECT.vercel.app/webhooks/ebay/account-deletion?challenge_code=test123

The challenge request should return:

    {"challengeResponse":"..."}

## 5. Register in eBay Developer Portal

Select:

    Production
    Alerts & Notifications
    Marketplace Account Deletion

Enter:

    Notification Endpoint URL:
    https://YOUR-PROJECT.vercel.app/webhooks/ebay/account-deletion

    Verification Token:
    The exact value used for EBAY_VERIFICATION_TOKEN

Then click Save and Send Test Notification.

## Production note

Vercel Functions do not provide a durable local filesystem. This starter
acknowledges POST requests and emits minimal logs, but a complete compliance
system should persist notification IDs in a durable database or queue,
deduplicate events, verify the eBay signature, and execute deletion or
irreversible anonymization of the relevant user data.
