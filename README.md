SIGON WHATSAPP BOT
==================

Desktop UI for exploring WhatsApp account connection architecture.

Supported architecture
-----------------------

WhatsApp Business Platform Cloud API is supported through environment
credentials. The application only performs a read-only phone-number lookup
when Connect is selected; it does not send messages or perform account actions.

Normal personal WhatsApp accounts do not expose an official Cloud API for this
kind of integration. Linked-device WhatsApp Web sessions are outside the scope
of this implementation and are not activated or simulated.

Required environment variables
------------------------------

- WHATSAPP_ACCESS_TOKEN
- WHATSAPP_PHONE_NUMBER_ID
- WHATSAPP_BUSINESS_ACCOUNT_ID
- WHATSAPP_APP_ID
- WHATSAPP_API_VERSION (optional, default: v23.0)

Set credentials in the terminal environment or a secret manager. Do not place
tokens in source code or commit them to version control.