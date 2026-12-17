"""奶蛋的界面主题：配色、样式表、线条图标、开关控件。"""
import tempfile
from pathlib import Path
from PySide6.QtCore import QByteArray, QLibraryInfo, QRectF, QSize, Qt, QTranslator
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QCheckBox, QMenu

BG="#FFFDF8"; CARD="#FFFFFF"; TEXT="#453928"; MUTED="#9A8C76"; LINE="#F4ECD8"; YOLK="#F9DA8B"; SOFT="#FFF6DC"

# 24x24 线条图标
ICONS={
    "action":'<path d="M13 3 5 13h6l-1 8 9-11h-6z"/>',
    "face":'<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5c2 2 5 2 7 0"/><path d="M9 9.5v.5M15 9.5v.5"/>',
    "dress":'<path d="M9 4 4 7l2 4 2-1v10h8V10l2 1 2-4-5-3c-1 2-5 2-6 0z"/>',
    "clock":'<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    "note":'<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h5"/>',
    "link":'<path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1"/><path d="M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1"/>',
    "cloud":'<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z"/>',
    "tools":'<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    "egg":'<path d="M12 3c4 0 7 6 7 10.5a7 7 0 0 1-14 0C5 9 8 3 12 3z"/>',
    "quiet":'<path d="M20 14.5A8 8 0 0 1 9.500 4a8 8 0 1 0 10.5 10.5z"/>',
    "settings":'<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    "quit":'<path d="M12 3v9"/><path d="M7 6a8 8 0 1 0 10 0"/>',
    "show":'<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="3"/>',
}

def _svg(body,color,width=1.8):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'

def icon(name,color=TEXT):
    renderer=QSvgRenderer(QByteArray(_svg(ICONS[name],color).encode())); pixmap=QPixmap(64,64); pixmap.fill(Qt.transparent)
    painter=QPainter(pixmap); renderer.render(painter,QRectF(0,0,64,64)); painter.end()
    return QIcon(pixmap)

def round_menu(menu):
    """去掉系统方框，让样式表里的圆角生效。"""
    menu.setWindowFlags(menu.windowFlags()|Qt.FramelessWindowHint|Qt.NoDropShadowWindowHint); menu.setAttribute(Qt.WA_TranslucentBackground)
    return menu

def new_menu(parent=None): return round_menu(QMenu(parent))

def submenu(menu,title,icon_name=None):
    child=round_menu(menu.addMenu(title))
    if icon_name:child.setIcon(icon(icon_name))
    return child

class Toggle(QCheckBox):
    """右侧带滑动开关的复选框。"""
    def sizeHint(self):
        size=super().sizeHint(); return QSize(max(46,self.fontMetrics().horizontalAdvance(self.text())+58),max(28,size.height()))
    def minimumSizeHint(self):return self.sizeHint()
    def hitButton(self,pos):return self.rect().contains(pos)
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setPen(QColor(TEXT))
        p.drawText(self.rect().adjusted(0,0,-54,0),Qt.AlignVCenter|Qt.AlignLeft,self.text())
        track=QRectF(self.width()-42,(self.height()-22)/2,40,22); p.setPen(Qt.NoPen)
        p.setBrush(QColor(YOLK if self.isChecked() else "#E6DCC6")); p.drawRoundedRect(track,11,11)
        p.setBrush(QColor("white")); p.drawEllipse(QRectF(track.x()+(21 if self.isChecked() else 3),track.y()+3,16,16))

def _asset(folder,name,body,color):
    path=folder/f"{name}.svg"; path.write_text(_svg(body,color,2.4),encoding="utf-8"); return path.as_posix()

def apply_theme(app):
    app.setStyle("Fusion")  # 固定浅色外观，不受 Windows 深色模式影响
    palette=QPalette()
    for role,color in ((QPalette.Window,BG),(QPalette.WindowText,TEXT),(QPalette.Base,CARD),(QPalette.AlternateBase,BG),(QPalette.Text,TEXT),(QPalette.Button,CARD),(QPalette.ButtonText,TEXT),(QPalette.Highlight,YOLK),(QPalette.HighlightedText,TEXT),(QPalette.PlaceholderText,MUTED),(QPalette.ToolTipBase,CARD),(QPalette.ToolTipText,TEXT)):
        palette.setColor(role,QColor(color))
    app.setPalette(palette)
    translator=QTranslator(app)  # 弹窗按钮显示中文
    if translator.load("qtbase_zh_CN",QLibraryInfo.path(QLibraryInfo.TranslationsPath)):app.installTranslator(translator)
    folder=Path(tempfile.gettempdir())/"naidan_ui"; folder.mkdir(exist_ok=True)
    down=_asset(folder,"down",'<path d="M6 9l6 6 6-6"/>',MUTED); up=_asset(folder,"up",'<path d="M6 15l6-6 6 6"/>',MUTED)
    right=_asset(folder,"right",'<path d="M9 6l6 6-6 6"/>',MUTED); check=_asset(folder,"check",'<path d="M5 12.500l4.500 4.500L19 7.500"/>',"#D9A83A")
    app.setStyleSheet(f"""
    QWidget {{ font-family:"Microsoft YaHei UI","Noto Sans CJK SC"; font-size:13px; color:{TEXT}; }}
    QMenu {{ background:{CARD}; border:1px solid {LINE}; border-radius:12px; padding:6px; }}
    QMenu::item {{ padding:7px 30px 7px 12px; border-radius:8px; margin:1px 0; }}
    QMenu::item:selected {{ background:{SOFT}; }}
    QMenu::icon {{ padding-left:8px; }}
    QMenu::separator {{ height:1px; background:{LINE}; margin:5px 8px; }}
    QMenu::right-arrow {{ image:url({right}); width:12px; height:12px; right:8px; }}
    QMenu::indicator {{ width:14px; height:14px; left:6px; }}
    QMenu::indicator:checked {{ image:url({check}); }}
    QPushButton {{ background:{CARD}; border:1px solid {LINE}; border-radius:9px; padding:7px 16px; }}
    QPushButton:hover {{ background:{SOFT}; border-color:{YOLK}; }}
    QPushButton:pressed {{ background:#FFEFC2; }}
    QPushButton:default, QPushButton#primary {{ background:{YOLK}; border-color:{YOLK}; font-weight:600; }}
    QLineEdit, QPlainTextEdit, QListWidget, QSpinBox, QComboBox {{ background:{CARD}; border:1px solid {LINE}; border-radius:9px; padding:5px 9px; selection-background-color:{SOFT}; selection-color:{TEXT}; }}
    QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {{ border-color:{YOLK}; }}
    QComboBox {{ padding-right:26px; min-height:20px; }}
    QComboBox::drop-down {{ border:none; width:26px; }}
    QComboBox::down-arrow {{ image:url({down}); width:12px; height:12px; }}
    QComboBox QAbstractItemView {{ background:{CARD}; border:1px solid {LINE}; selection-background-color:{SOFT}; selection-color:{TEXT}; outline:none; padding:4px; }}
    QSpinBox::up-button, QSpinBox::down-button {{ border:none; width:20px; }}
    QSpinBox::up-arrow {{ image:url({up}); width:10px; height:10px; }}
    QSpinBox::down-arrow {{ image:url({down}); width:10px; height:10px; }}
    QListWidget::item {{ padding:8px; border-radius:7px; }}
    QListWidget::item:selected {{ background:{SOFT}; color:{TEXT}; }}
    QSlider {{ min-height:22px; }}
    QSlider::groove:horizontal {{ height:5px; background:{LINE}; border-radius:2px; }}
    QSlider::sub-page:horizontal {{ background:{YOLK}; border-radius:2px; }}
    QSlider::handle:horizontal {{ background:{CARD}; border:2px solid {YOLK}; width:14px; height:14px; margin:-7px 0; border-radius:9px; }}
    QTabWidget::pane {{ background:{CARD}; border:1px solid {LINE}; border-radius:14px; top:6px; }}
    QTabBar::tab {{ background:transparent; border-radius:14px; padding:6px 17px; margin-right:4px; color:{MUTED}; }}
    QTabBar::tab:selected {{ background:{SOFT}; color:{TEXT}; font-weight:600; }}
    QTabWidget QWidget#page {{ background:transparent; }}
    QLabel#hint {{ color:{MUTED}; font-size:11px; }}
    QLabel#timer {{ font-size:25px; font-weight:600; padding:16px; background:{CARD}; border:1px solid {LINE}; border-radius:14px; }}
    """)
