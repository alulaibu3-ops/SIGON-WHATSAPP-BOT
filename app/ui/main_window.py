from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.ui.accounts import AccountsPage
from app.ui.dashboard import DashboardPage
from app.ui.settings import (
    PrivacyControlsPage,
    SettingsPage,
    StatusAutomationPage,
    TypingControlsPage,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SIGON WHATSAPP BOT")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 820)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Window
        )

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        title_bar = self._build_title_bar()
        root_layout.addWidget(title_bar)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        sidebar = self._build_sidebar()
        body_layout.addWidget(sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)
        content.addWidget(self._build_header())

        self.pages = QStackedWidget()
        self.dashboard = DashboardPage()
        self.pages.addWidget(self.dashboard)
        self.pages.addWidget(AccountsPage())
        self.pages.addWidget(PrivacyControlsPage())
        self.pages.addWidget(StatusAutomationPage())
        self.pages.addWidget(TypingControlsPage())
        self.pages.addWidget(SettingsPage())
        self.nav_group.idClicked.connect(self.pages.setCurrentIndex)
        content.addWidget(self.pages, 1)
        self.dashboard.normal_card.state_changed.connect(
            self._update_connection_indicator
        )
        self.dashboard.business_card.state_changed.connect(
            self._update_connection_indicator
        )

        content_container = QWidget()
        content_container.setLayout(content)
        body_layout.addWidget(content_container, 1)
        root_layout.addWidget(body, 1)

        self._apply_styles()
        self._drag_position = None

    def _build_title_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("titleBar")
        bar.setFixedHeight(38)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 0, 8, 0)

        brand = QLabel("SIGON")
        brand.setObjectName("windowBrand")
        layout.addWidget(brand)
        layout.addStretch()

        self.minimize_button = QPushButton("−")
        self.maximize_button = QPushButton("□")
        self.close_button = QPushButton("×")
        for button in (
            self.minimize_button,
            self.maximize_button,
            self.close_button,
        ):
            button.setObjectName("windowButton")
            button.setFixedSize(34, 28)

        self.close_button.setObjectName("closeButton")
        self.minimize_button.clicked.connect(self.showMinimized)
        self.maximize_button.clicked.connect(self._toggle_maximize)
        self.close_button.clicked.connect(self.close)

        layout.addWidget(self.minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(self.close_button)
        return bar

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(238)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 18, 14, 18)
        layout.setSpacing(6)

        logo = QLabel("SIGON")
        logo.setObjectName("appLogo")
        app_name = QLabel("WHATSAPP BOT")
        app_name.setObjectName("appLogoSub")
        layout.addWidget(logo)
        layout.addWidget(app_name)
        layout.addSpacing(18)

        nav_items = [
            ("Dashboard", "01"),
            ("WhatsApp Accounts", "02"),
            ("Privacy Controls", "03"),
            ("Status Automation", "04"),
            ("Typing Controls", "05"),
            ("Settings", "06"),
        ]
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        for index, (label, number) in enumerate(nav_items):
            button = QPushButton(f"{number}    {label}")
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setFixedHeight(46)
            self.nav_group.addButton(button, index)
            layout.addWidget(button)

        layout.addStretch()
        footer = QLabel("Desktop interface")
        footer.setObjectName("sidebarFooter")
        layout.addWidget(footer)

        first_button = self.nav_group.button(0)
        first_button.setChecked(True)
        return sidebar

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(68)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(28, 0, 28, 0)

        title = QLabel("SIGON WHATSAPP BOT")
        title.setObjectName("headerTitle")
        layout.addWidget(title)
        layout.addStretch()

        self.normal_indicator = self._connection_indicator("Normal", False)
        self.business_indicator = self._connection_indicator("Business", False)
        layout.addWidget(self.normal_indicator)
        layout.addWidget(self.business_indicator)
        return header

    def _connection_indicator(self, label: str, connected: bool) -> QFrame:
        frame = QFrame()
        frame.setObjectName("headerIndicator")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(10, 7, 10, 7)
        layout.setSpacing(7)

        dot = QLabel("●")
        dot.setObjectName("indicatorOffline")
        text = QLabel(label)
        text.setObjectName("indicatorText")
        layout.addWidget(dot)
        layout.addWidget(text)
        frame.dot_label = dot
        return frame

    def _update_connection_indicator(
        self,
        account_kind: str,
        _state: str,
        connected: bool,
    ) -> None:
        indicator = (
            self.normal_indicator
            if account_kind == "normal"
            else self.business_indicator
        )
        indicator.dot_label.setObjectName(
            "indicatorOnline" if connected else "indicatorOffline"
        )
        indicator.dot_label.style().unpolish(indicator.dot_label)
        indicator.dot_label.style().polish(indicator.dot_label)

    def _toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
            self.maximize_button.setText("□")
        else:
            self.showMaximized()
            self.maximize_button.setText("❐")

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = event.globalPosition().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._drag_position is not None and event.buttons() == Qt.MouseButton.LeftButton:
            if self.isMaximized():
                self.showNormal()
            delta = event.globalPosition().toPoint() - self._drag_position
            self.move(self.pos() + delta)
            self._drag_position = event.globalPosition().toPoint()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        self._drag_position = None
        super().mouseReleaseEvent(event)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            * {
                font-family: "Segoe UI", "Arial";
                color: #edf5f1;
            }
            QWidget#root {
                background: #0b0d0c;
            }
            QFrame#titleBar {
                background: #080a09;
                border-bottom: 1px solid #202522;
            }
            QLabel#windowBrand {
                color: #7a8b82;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 2px;
            }
            QPushButton#windowButton, QPushButton#closeButton {
                border: none;
                border-radius: 6px;
                background: transparent;
                color: #8f9a94;
                font-size: 15px;
            }
            QPushButton#windowButton:hover {
                background: #1a201d;
                color: #ffffff;
            }
            QPushButton#closeButton:hover {
                background: #8e2d36;
                color: #ffffff;
            }
            QFrame#sidebar {
                background: #111412;
                border-right: 1px solid #242925;
            }
            QLabel#appLogo {
                color: #36c78a;
                font-size: 25px;
                font-weight: 800;
                letter-spacing: 3px;
            }
            QLabel#appLogoSub {
                color: #87958e;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
            }
            QPushButton#navButton {
                text-align: left;
                padding-left: 13px;
                border: none;
                border-radius: 8px;
                background: transparent;
                color: #98a49e;
                font-size: 13px;
            }
            QPushButton#navButton:hover {
                background: #191d1a;
                color: #ffffff;
            }
            QPushButton#navButton:checked {
                background: #183728;
                color: #64dfa7;
                font-weight: 700;
                border-left: 3px solid #36c78a;
            }
            QLabel#sidebarFooter {
                color: #59635e;
                font-size: 11px;
                padding-left: 12px;
            }
            QFrame#header {
                background: #0f1210;
                border-bottom: 1px solid #202522;
            }
            QLabel#headerTitle {
                color: #bfc8c3;
                font-size: 14px;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QFrame#headerIndicator {
                background: #171b18;
                border: 1px solid #252c27;
                border-radius: 8px;
            }
            QLabel#indicatorOffline {
                color: #69746e;
                font-size: 9px;
            }
            QLabel#indicatorOnline {
                color: #36c78a;
                font-size: 9px;
            }
            QLabel#indicatorText {
                color: #96a39d;
                font-size: 11px;
            }
            QLabel#pageTitle {
                color: #edf5f1;
                font-size: 26px;
                font-weight: 700;
            }
            QLabel#pageSubtitle {
                color: #829087;
                font-size: 13px;
            }
            QFrame#accountCard, QFrame#settingsRow {
                background: #121614;
                border: 1px solid #252c28;
                border-radius: 12px;
            }
            QLabel#cardTitle, QLabel#settingsTitle {
                color: #f1f7f4;
                font-size: 15px;
                font-weight: 700;
            }
            QLabel#mutedText {
                color: #829087;
                font-size: 12px;
            }
            QLabel#sectionEyebrow {
                color: #66736d;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QLabel#statusOffline {
                color: #9aa69f;
                font-size: 13px;
                font-weight: 600;
            }
            QLabel#statusPending {
                color: #55d69a;
                font-size: 13px;
                font-weight: 600;
            }
            QLabel#statusError {
                color: #e59a91;
                font-size: 13px;
                font-weight: 600;
            }
            QLineEdit#messageInput,
            QTextEdit#messageInput,
            QComboBox#messageInput {
                min-height: 36px;
                border: 1px solid #303a34;
                border-radius: 8px;
                background: #0d100e;
                color: #edf5f1;
                padding: 6px 10px;
            }
            QLineEdit#messageInput:focus,
            QTextEdit#messageInput:focus,
            QComboBox#messageInput:focus {
                border-color: #36c78a;
            }
            QFrame#qrFrame {
                min-height: 230px;
                background: #0d100e;
                border: 1px dashed #303933;
                border-radius: 10px;
            }
            QLabel#qrIcon {
                min-width: 82px;
                max-width: 82px;
                min-height: 82px;
                max-height: 82px;
                border: 2px solid #38453e;
                border-radius: 12px;
                color: #59675f;
                font-size: 20px;
                font-weight: 700;
            }
            QLabel#qrPlaceholder {
                color: #66736d;
                font-size: 11px;
            }
            QPushButton#primaryButton {
                min-height: 40px;
                border: none;
                border-radius: 8px;
                background: #2dbb7d;
                color: #07130e;
                font-size: 13px;
                font-weight: 700;
            }
            QPushButton#primaryButton:hover {
                background: #48d39a;
            }
            QPushButton#primaryButton:disabled {
                background: #1d382b;
                color: #6f887b;
            }
            QPushButton#secondaryButton {
                min-height: 40px;
                border: 1px solid #303a34;
                border-radius: 8px;
                background: #171c19;
                color: #b8c4be;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton#secondaryButton:hover {
                border-color: #3d5146;
                background: #1c231f;
            }
            QPushButton#secondaryButton:disabled {
                color: #59645e;
                border-color: #252b27;
            }
            QLabel#pillLabel {
                background: #1c231f;
                border: 1px solid #303a34;
                border-radius: 10px;
                padding: 6px 10px;
                color: #95a59d;
                font-size: 11px;
            }
            QLabel#unsupportedLabel {
                background: #2b2419;
                border: 1px solid #59472b;
                border-radius: 7px;
                padding: 6px 8px;
                color: #d4ad69;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QCheckBox#unsupportedToggle {
                color: #66736d;
                font-size: 12px;
            }
            """
        )