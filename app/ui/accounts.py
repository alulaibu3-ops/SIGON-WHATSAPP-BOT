from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class AccountsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(18)

        heading = QLabel("WhatsApp Accounts")
        heading.setObjectName("pageTitle")
        subtitle = QLabel("Configure account profiles for connection management.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(heading)
        layout.addWidget(subtitle)

        normal = self._account_row(
            "Normal WhatsApp",
            "Personal account",
            "Official API unsupported",
        )
        business = self._account_row(
            "WhatsApp Business",
            "Cloud API account",
            "Environment credentials",
        )
        layout.addWidget(normal)
        layout.addWidget(business)
        layout.addStretch()

    def _account_row(
        self,
        name: str,
        account_type: str,
        state: str,
    ) -> QFrame:
        row = QFrame()
        row.setObjectName("settingsRow")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(16)

        text = QVBoxLayout()
        text.setSpacing(4)
        title = QLabel(name)
        title.setObjectName("settingsTitle")
        meta = QLabel(account_type)
        meta.setObjectName("mutedText")
        text.addWidget(title)
        text.addWidget(meta)
        layout.addLayout(text)

        layout.addStretch()

        state_label = QLabel(state)
        state_label.setObjectName("pillLabel")
        layout.addWidget(state_label)

        configure = QPushButton("Configure")
        configure.setObjectName("secondaryButton")
        configure.setFixedWidth(110)
        layout.addWidget(configure)
        configure.setEnabled(name != "Normal WhatsApp")
        if name == "Normal WhatsApp":
            configure.setToolTip(
                "Official personal-account API connection is unsupported."
            )
        else:
            configure.setToolTip(
                "Use WHATSAPP_ACCESS_TOKEN and "
                "WHATSAPP_PHONE_NUMBER_ID in the project .env file."
            )
        return row