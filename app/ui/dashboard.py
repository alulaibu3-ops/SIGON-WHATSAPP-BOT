from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.whatsapp.business_account import WhatsAppBusinessCloudAccount
from app.whatsapp.connection import ConnectionResult, ConnectionState, SendResult
from app.whatsapp.normal_account import NormalAccount


class CloudAPICheckWorker(QObject):
    finished = Signal(object)

    def __init__(self, account: WhatsAppBusinessCloudAccount) -> None:
        super().__init__()
        self.account = account

    def run(self) -> None:
        self.finished.emit(self.account.check_connection())


class MessageSendWorker(QObject):
    finished = Signal(object)

    def __init__(
        self,
        account: WhatsAppBusinessCloudAccount,
        recipient: str,
        message_mode: str,
        message_text: str,
        template_name: str,
        language_code: str,
    ) -> None:
        super().__init__()
        self.account = account
        self.recipient = recipient
        self.message_mode = message_mode
        self.message_text = message_text
        self.template_name = template_name
        self.language_code = language_code

    def run(self) -> None:
        if self.message_mode == "Template":
            result = self.account.send_template_message(
                self.recipient,
                self.template_name,
                self.language_code,
            )
        else:
            result = self.account.send_text_message(
                self.recipient,
                self.message_text,
            )
        self.finished.emit(result)


class AccountCard(QFrame):
    state_changed = Signal(str, str, bool)

    def __init__(
        self,
        title: str,
        subtitle: str,
        account: object,
        account_kind: str,
    ) -> None:
        super().__init__()
        self.setObjectName("accountCard")
        self.connected = False
        self.account = account
        self.account_kind = account_kind
        self.check_thread = None
        self.check_worker = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(14)

        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("mutedText")

        header = QVBoxLayout()
        header.setSpacing(4)
        header.addWidget(title_label)
        header.addWidget(subtitle_label)
        layout.addLayout(header)

        status_row = QVBoxLayout()
        status_row.setSpacing(6)
        status_label = QLabel("CONNECTION")
        status_label.setObjectName("sectionEyebrow")
        self.status_value = QLabel("Disconnected")
        self.status_value.setObjectName("statusOffline")
        status_row.addWidget(status_label)
        status_row.addWidget(self.status_value)
        layout.addLayout(status_row)

        self.detail_label = QLabel("No active connection.")
        self.detail_label.setObjectName("mutedText")
        self.detail_label.setWordWrap(True)
        layout.addWidget(self.detail_label)

        self.qr_frame = QFrame()
        self.qr_frame.setObjectName("qrFrame")
        qr_layout = QVBoxLayout(self.qr_frame)
        qr_layout.setContentsMargins(16, 16, 16, 16)
        qr_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.qr_icon = QLabel(
            "API" if account_kind == "business" else "N/A"
        )
        self.qr_icon.setObjectName("qrIcon")
        self.qr_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if account_kind == "business":
            self.qr_label = QLabel("Cloud API — no QR linking")
        else:
            self.qr_label = QLabel("Official personal API unavailable")
        self.qr_label.setObjectName("qrPlaceholder")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_layout.addWidget(self.qr_icon)
        qr_layout.addWidget(self.qr_label)
        layout.addWidget(self.qr_frame)

        actions = QGridLayout()
        actions.setSpacing(10)
        self.connect_button = QPushButton("Connect")
        self.connect_button.setObjectName("primaryButton")
        self.disconnect_button = QPushButton("Disconnect")
        self.disconnect_button.setObjectName("secondaryButton")
        self.disconnect_button.setEnabled(False)
        actions.addWidget(self.connect_button, 0, 0)
        actions.addWidget(self.disconnect_button, 0, 1)
        layout.addLayout(actions)

        self.connect_button.clicked.connect(self.connect_account)
        self.disconnect_button.clicked.connect(self.disconnect_account)

    def connect_account(self) -> None:
        if self.account_kind == "normal":
            self._apply_result(self.account.check_connection())
            return

        self.status_value.setText("Checking credentials")
        self.status_value.setObjectName("statusPending")
        self.status_value.style().unpolish(self.status_value)
        self.status_value.style().polish(self.status_value)
        self.detail_label.setText("Validating environment credentials with Meta.")
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)

        self.check_thread = QThread(self)
        self.check_worker = CloudAPICheckWorker(self.account)
        self.check_worker.moveToThread(self.check_thread)
        self.check_thread.started.connect(self.check_worker.run)
        self.check_worker.finished.connect(self._cloud_check_finished)
        self.check_worker.finished.connect(self.check_thread.quit)
        self.check_thread.finished.connect(self.check_worker.deleteLater)
        self.check_thread.finished.connect(self.check_thread.deleteLater)
        self.check_thread.start()

    def _cloud_check_finished(self, result: ConnectionResult) -> None:
        self.check_worker = None
        self.check_thread = None
        self._apply_result(result)

    def _apply_result(self, result: ConnectionResult) -> None:
        self.connected = result.success
        if result.success:
            self.status_value.setText("Connected")
        elif result.state == ConnectionState.ERROR:
            self.status_value.setText("Failed")
        else:
            self.status_value.setText(result.state.value)
        self.detail_label.setText(result.message)

        if result.state == ConnectionState.CONNECTED:
            self.status_value.setObjectName("statusPending")
            if result.account_name:
                self.detail_label.setText(
                    f"{result.message} Account: {result.account_name}"
                )
        elif result.state == ConnectionState.ERROR:
            self.status_value.setObjectName("statusError")
        else:
            self.status_value.setObjectName("statusOffline")

        self.status_value.style().unpolish(self.status_value)
        self.status_value.style().polish(self.status_value)
        self.connect_button.setEnabled(not result.success)
        self.disconnect_button.setEnabled(result.success)
        self.state_changed.emit(
            self.account_kind,
            result.state.value,
            result.success,
        )

    def disconnect_account(self) -> None:
        result = self.account.disconnect()
        self.connected = False
        self.status_value.setText(result.state.value)
        self.status_value.setObjectName("statusOffline")
        self.status_value.style().unpolish(self.status_value)
        self.status_value.style().polish(self.status_value)
        self.detail_label.setText(result.message)
        if self.account_kind == "business":
            self.qr_label.setText("Cloud API — no QR linking")
        else:
            self.qr_label.setText("Official personal API unavailable")
        self.connect_button.setEnabled(True)
        self.disconnect_button.setEnabled(False)
        self.state_changed.emit(
            self.account_kind,
            result.state.value,
            False,
        )


class DashboardPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(22)

        heading = QLabel("Dashboard")
        heading.setObjectName("pageTitle")
        subtitle = QLabel("Manage and monitor your WhatsApp account connections.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(heading)
        layout.addWidget(subtitle)

        cards = QGridLayout()
        cards.setSpacing(20)
        cards.setContentsMargins(0, 4, 0, 0)
        self.normal_card = AccountCard(
            "NORMAL WHATSAPP",
            "Personal WhatsApp account",
            NormalAccount(),
            "normal",
        )
        self.business_card = AccountCard(
            "WHATSAPP BUSINESS",
            "Business WhatsApp account",
            WhatsAppBusinessCloudAccount(),
            "business",
        )
        cards.addWidget(self.normal_card, 0, 0)
        cards.addWidget(self.business_card, 0, 1)
        cards.setColumnStretch(0, 1)
        cards.setColumnStretch(1, 1)
        layout.addLayout(cards)

        messaging = QFrame()
        messaging.setObjectName("settingsRow")
        messaging_layout = QVBoxLayout(messaging)
        messaging_layout.setContentsMargins(18, 16, 18, 16)
        messaging_layout.setSpacing(10)

        messaging_title = QLabel("Business message test")
        messaging_title.setObjectName("settingsTitle")
        messaging_layout.addWidget(messaging_title)

        recipient_label = QLabel("Recipient number")
        recipient_label.setObjectName("mutedText")
        messaging_layout.addWidget(recipient_label)
        self.recipient_input = QLineEdit()
        self.recipient_input.setPlaceholderText("Digits only, without +")
        self.recipient_input.setObjectName("messageInput")
        messaging_layout.addWidget(self.recipient_input)

        mode_row = QVBoxLayout()
        mode_label = QLabel("Message type")
        mode_label.setObjectName("mutedText")
        mode_row.addWidget(mode_label)
        self.message_mode = QComboBox()
        self.message_mode.setObjectName("messageInput")
        self.message_mode.addItems(["Text", "Approved template"])
        mode_row.addWidget(self.message_mode)
        messaging_layout.addLayout(mode_row)

        self.template_fields = QFrame()
        template_layout = QGridLayout(self.template_fields)
        template_layout.setContentsMargins(0, 0, 0, 0)
        template_layout.setSpacing(8)
        template_layout.addWidget(QLabel("Template name"), 0, 0)
        template_layout.addWidget(QLabel("Language code"), 0, 1)
        self.template_name = QLineEdit()
        self.template_name.setPlaceholderText("Approved template name")
        self.template_name.setObjectName("messageInput")
        self.language_code = QLineEdit()
        self.language_code.setPlaceholderText("en_US")
        self.language_code.setObjectName("messageInput")
        template_layout.addWidget(self.template_name, 1, 0)
        template_layout.addWidget(self.language_code, 1, 1)
        self.template_fields.setVisible(False)
        messaging_layout.addWidget(self.template_fields)
        self.message_mode.currentTextChanged.connect(self._update_message_mode)

        message_label = QLabel("Text message")
        message_label.setObjectName("mutedText")
        messaging_layout.addWidget(message_label)
        self.message_input = QTextEdit()
        self.message_input.setObjectName("messageInput")
        self.message_input.setPlaceholderText("Enter a text message")
        self.message_input.setMaximumHeight(90)
        messaging_layout.addWidget(self.message_input)

        self.send_status = QLabel(
            "Connect the WhatsApp Business account before sending."
        )
        self.send_status.setObjectName("mutedText")
        self.send_status.setWordWrap(True)
        messaging_layout.addWidget(self.send_status)

        self.send_button = QPushButton("Send Message")
        self.send_button.setObjectName("primaryButton")
        self.send_button.setFixedHeight(40)
        self.send_button.setEnabled(False)
        messaging_layout.addWidget(self.send_button)

        self.send_thread = None
        self.send_worker = None
        self.send_button.clicked.connect(self.send_message)
        self.business_card.state_changed.connect(
            self._update_send_availability
        )

        layout.addWidget(messaging)

    def _update_message_mode(self, mode: str) -> None:
        template_mode = mode == "Approved template"
        self.template_fields.setVisible(template_mode)
        self.message_input.setVisible(not template_mode)

    def _update_send_availability(
        self,
        account_kind: str,
        _state: str,
        connected: bool,
    ) -> None:
        if account_kind == "business":
            self.send_button.setEnabled(connected)
            if connected:
                self.send_status.setText(
                    "Ready. Sending occurs only when Send Message is pressed."
                )
            else:
                self.send_status.setText(
                    "Connect the WhatsApp Business account before sending."
                )

    def send_message(self) -> None:
        if not self.business_card.connected:
            self.send_status.setText(
                "Connect the WhatsApp Business account first."
            )
            return

        recipient = self.recipient_input.text().strip()
        mode = self.message_mode.currentText()
        message_text = self.message_input.toPlainText()
        template_name = self.template_name.text()
        language_code = self.language_code.text()

        self.send_status.setText("Sending...")
        self.send_status.setObjectName("statusPending")
        self.send_status.style().unpolish(self.send_status)
        self.send_status.style().polish(self.send_status)
        self.send_button.setEnabled(False)

        self.send_thread = QThread(self)
        self.send_worker = MessageSendWorker(
            self.business_card.account,
            recipient,
            mode,
            message_text,
            template_name,
            language_code,
        )
        self.send_worker.moveToThread(self.send_thread)
        self.send_thread.started.connect(self.send_worker.run)
        self.send_worker.finished.connect(self._send_finished)
        self.send_worker.finished.connect(self.send_thread.quit)
        self.send_thread.finished.connect(self.send_worker.deleteLater)
        self.send_thread.finished.connect(self.send_thread.deleteLater)
        self.send_thread.start()

    def _send_finished(self, result: SendResult) -> None:
        self.send_worker = None
        self.send_thread = None
        self.send_status.setText(result.message)
        if result.success:
            self.send_status.setObjectName("statusPending")
            self.send_status.setText(
                f"{result.message} Message ID: {result.message_id}"
            )
        else:
            self.send_status.setObjectName("statusError")
        self.send_status.style().unpolish(self.send_status)
        self.send_status.style().polish(self.send_status)
        self.send_button.setEnabled(self.business_card.connected)