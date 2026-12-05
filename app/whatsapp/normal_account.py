from app.whatsapp.connection import ConnectionResult, ConnectionState


class NormalAccount:
    name = "Normal WhatsApp"
    official_personal_api_supported = False

    def check_connection(self) -> ConnectionResult:
        return ConnectionResult(
            success=False,
            state=ConnectionState.UNSUPPORTED,
            message=(
                "Official personal-account API access is not available. "
                "Linked WhatsApp Web sessions are separate and are not "
                "implemented in this application."
            ),
        )

    def disconnect(self) -> ConnectionResult:
        return ConnectionResult(
            success=True,
            state=ConnectionState.DISCONNECTED,
            message="No personal-account connection is active.",
        )