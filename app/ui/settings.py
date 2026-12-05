from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class UnsupportedToggle(QCheckBox):
    def __init__(self, label: str) -> None:
        super().__init__(label)
        self.setChecked(False)
        self.setEnabled(False)
        self.setObjectName("unsupportedToggle")


class FeatureRow(QFrame):
    def __init__(
        self,
        title: str,
        description: str,
        unsupported_reason: str,
    ) -> None:
        super().__init__()
        self.setObjectName("settingsRow")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(18)

        text = QVBoxLayout()
        text.setSpacing(5)
        title_label = QLabel(title)
        title_label.setObjectName("settingsTitle")
        description_label = QLabel(description)
        description_label.setObjectName("mutedText")
        description_label.setWordWrap(True)
        text.addWidget(title_label)
        text.addWidget(description_label)
        layout.addLayout(text, 1)

        unsupported = QLabel("UNSUPPORTED")
        unsupported.setObjectName("unsupportedLabel")
        unsupported.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(unsupported)

        reason = QLabel(unsupported_reason)
        reason.setObjectName("mutedText")
        reason.setWordWrap(True)
        reason.setFixedWidth(250)
        layout.addWidget(reason)

        layout.addWidget(UnsupportedToggle("Enable"))


class PrivacyControlsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)

        title = QLabel("Privacy Controls")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Review requested privacy behaviors and their platform support.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addWidget(FeatureRow(
            "Single Grey Tick Privacy",
            "Hide delivery/read confirmation behavior in chats.",
            "WhatsApp does not provide a public control for this behavior.",
        ))
        layout.addWidget(FeatureRow(
            "View Once Media",
            "Configure handling of disappearing view-once media.",
            "View-once restrictions must not be bypassed or manipulated.",
        ))
        layout.addWidget(FeatureRow(
            "Online Presence",
            "Control whether online presence is visible.",
            "Privacy behavior is controlled by WhatsApp and is unsupported here.",
        ))
        layout.addStretch()


class StatusAutomationPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)

        title = QLabel("Status Automation")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Status-viewing behavior and platform limitations.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(FeatureRow(
            "Automatic Status Viewing",
            "Automatically view incoming status updates.",
            "Automatic viewing requires unsupported private protocol behavior.",
        ))
        layout.addStretch()


class TypingControlsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)

        title = QLabel("Typing Controls")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Typing-presence behavior and platform limitations.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(FeatureRow(
            "Fake Typing Indicator",
            "Simulate a typing presence for selected conversations.",
            "Manipulating typing presence through private protocols is unsupported.",
        ))
        layout.addStretch()


class SettingsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Application preferences.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        general = QFrame()
        general.setObjectName("settingsRow")
        general_layout = QVBoxLayout(general)
        general_layout.setContentsMargins(18, 16, 18, 16)
        general_layout.setSpacing(6)
        general_layout.addWidget(QLabel("Application"))
        app_name = QLabel("SIGON WHATSAPP BOT")
        app_name.setObjectName("settingsTitle")
        general_layout.addWidget(app_name)
        general_layout.addWidget(QLabel("WhatsApp authentication is not configured in this version."))
        layout.addWidget(general)
        layout.addStretch()