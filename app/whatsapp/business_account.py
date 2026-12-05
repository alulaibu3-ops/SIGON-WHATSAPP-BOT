import json
import re
import urllib.error
import urllib.parse
import urllib.request
import re

from app.core.security import read_environment_value, redact_sensitive_text
from app.whatsapp.connection import (
    ConnectionResult,
    ConnectionState,
    SendResult,
)


class WhatsAppBusinessCloudAccount:
    name = "WhatsApp Business"
    request_timeout_seconds = 10

    def __init__(self) -> None:
        self.access_token = read_environment_value("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id = read_environment_value("WHATSAPP_PHONE_NUMBER_ID")
        self.business_account_id = read_environment_value(
            "WHATSAPP_BUSINESS_ACCOUNT_ID"
        )
        self.app_id = read_environment_value("WHATSAPP_APP_ID")
        self.graph_api_version = read_environment_value("WHATSAPP_API_VERSION")

    def refresh_environment(self) -> None:
        self.access_token = read_environment_value("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id = read_environment_value("WHATSAPP_PHONE_NUMBER_ID")
        self.business_account_id = read_environment_value(
            "WHATSAPP_BUSINESS_ACCOUNT_ID"
        )
        self.app_id = read_environment_value("WHATSAPP_APP_ID")
        self.graph_api_version = read_environment_value("WHATSAPP_API_VERSION")

    def configuration_status(self) -> tuple[bool, str]:
        missing = []
        if not self.access_token:
            missing.append("WHATSAPP_ACCESS_TOKEN")
        if not self.phone_number_id:
            missing.append("WHATSAPP_PHONE_NUMBER_ID")
        if not self.graph_api_version:
            missing.append("WHATSAPP_API_VERSION")
        if missing:
            return False, "Missing: " + ", ".join(missing)
        if not re.fullmatch(r"v\d+(?:\.\d+)?", self.graph_api_version):
            return False, "Invalid WHATSAPP_API_VERSION format; use a value such as v27.0"
        return True, "Environment credentials detected"

    def check_connection(self) -> ConnectionResult:
        self.refresh_environment()
        configured, configuration_message = self.configuration_status()
        if not configured:
            return ConnectionResult(
                success=False,
                state=ConnectionState.CONFIGURATION_REQUIRED,
                message=configuration_message,
            )

        query = urllib.parse.urlencode({
            "fields": "id,display_phone_number,verified_name"
        })
        url = (
            f"https://graph.facebook.com/{self.graph_api_version}/"
            f"{urllib.parse.quote(self.phone_number_id, safe='')}"
            f"?{query}"
        )
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Accept": "application/json",
            },
            method="GET",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.request_timeout_seconds,
            ) as response:
                if response.status != 200:
                    return ConnectionResult(
                        success=False,
                        state=ConnectionState.ERROR,
                        message=f"Meta API returned HTTP {response.status}.",
                    )
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = ""
            try:
                error_payload = json.loads(error.read().decode("utf-8"))
                detail = error_payload.get("error", {}).get("message", "")
            except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
                detail = ""
            safe_detail = redact_sensitive_text(detail)
            return ConnectionResult(
                success=False,
                state=ConnectionState.ERROR,
                message=f"Meta API error ({error.code}). {safe_detail}".strip(),
            )
        except urllib.error.URLError as error:
            reason = redact_sensitive_text(str(error.reason))
            return ConnectionResult(
                success=False,
                state=ConnectionState.ERROR,
                message=f"Network error: {reason}",
            )
        except (TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
            return ConnectionResult(
                success=False,
                state=ConnectionState.ERROR,
                message=f"Could not validate the API response: {error}",
            )

        returned_id = payload.get("id")
        if returned_id != self.phone_number_id:
            return ConnectionResult(
                success=False,
                state=ConnectionState.ERROR,
                message="The API response did not match the configured phone number ID.",
            )

        display_name = payload.get("verified_name") or payload.get(
            "display_phone_number"
        )
        return ConnectionResult(
            success=True,
            state=ConnectionState.CONNECTED,
            message="Cloud API credentials and phone number verified.",
            account_name=display_name,
        )

    def disconnect(self) -> ConnectionResult:
        return ConnectionResult(
            success=True,
            state=ConnectionState.DISCONNECTED,
            message="Cloud API connection cleared locally.",
        )

    def send_text_message(
        self,
        recipient_number: str,
        text: str,
    ) -> SendResult:
        recipient = recipient_number.strip().replace(" ", "")
        if not re.fullmatch(r"\d{8,15}", recipient):
            return SendResult(
                success=False,
                message="Enter a valid recipient number with 8 to 15 digits.",
            )
        if not text.strip():
            return SendResult(
                success=False,
                message="Enter a text message.",
            )
        return self._send_payload({
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "text",
            "text": {"body": text.strip()},
        })

    def send_template_message(
        self,
        recipient_number: str,
        template_name: str,
        language_code: str,
    ) -> SendResult:
        recipient = recipient_number.strip().replace(" ", "")
        template = template_name.strip()
        language = language_code.strip()
        if not re.fullmatch(r"\d{8,15}", recipient):
            return SendResult(
                success=False,
                message="Enter a valid recipient number with 8 to 15 digits.",
            )
        if not re.fullmatch(r"[A-Za-z0-9_]{1,100}", template):
            return SendResult(
                success=False,
                message="Enter a valid approved template name.",
            )
        if not re.fullmatch(r"[A-Za-z]{2}(?:_[A-Z]{2})?", language):
            return SendResult(
                success=False,
                message="Enter a valid template language code.",
            )
        return self._send_payload({
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "template",
            "template": {
                "name": template,
                "language": {"code": language},
            },
        })

    def _send_payload(self, payload: dict) -> SendResult:
        self.refresh_environment()
        configured, configuration_message = self.configuration_status()
        if not configured:
            return SendResult(
                success=False,
                message=configuration_message,
            )

        url = (
            f"https://graph.facebook.com/{self.graph_api_version}/"
            f"{urllib.parse.quote(self.phone_number_id, safe='')}/messages"
        )
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.request_timeout_seconds,
            ) as response:
                response_payload = json.loads(
                    response.read().decode("utf-8")
                )
        except urllib.error.HTTPError as error:
            detail = ""
            try:
                error_payload = json.loads(error.read().decode("utf-8"))
                api_error = error_payload.get("error", {})
                detail = api_error.get("message", "")
            except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
                detail = ""
            return SendResult(
                success=False,
                message=f"Meta API error ({error.code}). "
                f"{redact_sensitive_text(detail)}".strip(),
            )
        except urllib.error.URLError as error:
            return SendResult(
                success=False,
                message=f"Network error: {redact_sensitive_text(str(error.reason))}",
            )
        except (TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
            return SendResult(
                success=False,
                message=f"Could not validate the API response: "
                f"{redact_sensitive_text(str(error))}",
            )

        messages = response_payload.get("messages")
        message_id = (
            messages[0].get("id")
            if isinstance(messages, list) and messages
            else None
        )
        if not message_id:
            return SendResult(
                success=False,
                message="Meta API accepted the request but returned no message ID.",
            )
        return SendResult(
            success=True,
            message="Message submitted successfully.",
            message_id=message_id,
        )