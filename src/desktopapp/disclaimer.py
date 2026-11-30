"""Explicit, per-launch GUI consent. No camera access or remembered acceptance."""
import re
from PySide6 import QtCore,QtWidgets as W
from .i18n import language, tr
from .paths import ROOT
from .theme import WINDOW as STYLE

HEADING='## 风险告知与使用声明'
DOCUMENTS={
    'zh':('docs/zh-CN/notices.md',HEADING),
    'en':('docs/en/notices.md','## Risk notice and use statement'),
}
SUMMARY=(
    '<p><b>本工具属于非官方独立研究，仅供学习与技术交流，与索尼无隶属、授权或背书关系。</b></p>'
    '<h3 style="font-size:21px;color:#a51524;">重要：可能变砖，且不保证救回</h3>'
    '<p><b>修改相机可能导致无法开机、反复重启、拍摄或回放时崩溃、功能异常或数据丢失，'
    '也可能影响官方更新、保修或维修，甚至需要付费维修或更换主板。</b></p>'
    '<p><b>写入成功、完整读回及离线测试通过，都不代表启动安全或所有模式稳定。'
    '名称、图标等显示资源修改同样存在风险；当前开发版新增功能尚未全部完成实机验收。</b></p>'
    '<p><b>一键恢复不是完整系统重装，不保证能救回相机；备份、相机初始化或官方升级也不保证能够恢复。'
    '出现错误、断连或结果不明时，请停止写入、保留诊断，不要反复点击安装或恢复。</b></p>'
    '<h3 style="font-size:21px;color:#a51524;">禁止一切商用牟利行为</h3>'
    '<p style="font-size:18px;color:#c62828;font-weight:700;"><b>禁止一切商用牟利行为。本人明确反对收费代刷、远程收费安装、倒卖或打包售卖工具、付费解锁、'
    '制作或售卖激活码／加密狗，以及捆绑硬件牟利等行为。本项目免费提供，作者不提供有偿代刷，'
    '也未授权任何人以作者名义开展上述收费业务。</b></p>'
    '<h3 style="font-size:19px;color:#a51524;">严禁冒充官方或作者授权</h3>'
    '<p><b>作者从未授权任何人以作者或索尼官方名义开展收费服务、宣传或承诺保修。'
    '严禁冒充索尼官方、作者本人或授权服务商；第三方收费不代表作者参与、认可、背书或担保。</b></p>'
    '<p><b>仅操作本人合法持有或已获机主明确授权的设备；请妥善备份重要数据。'
    '如无法承担设备损坏与维修风险，请退出。</b></p>'
    '<p><b>本发行版的项目原创代码采用标准 PolyForm Noncommercial License 1.0.0。第三方及旧版许可分别保留；'
    '本声明不排除法律禁止免除的责任。</b></p>'
)
SUMMARY_EN=(
    '<p><b>This is an unofficial, independent research tool for learning and technical discussion. '
    'It is not affiliated with, authorized or endorsed by Sony.</b></p>'
    '<h3 style="font-size:21px;color:#a51524;">Important: the camera may be bricked, and recovery is not guaranteed</h3>'
    '<p><b>Modifications can cause boot failure, repeated restarts, crashes during capture or playback, '
    'malfunctions or data loss. They may affect official updates, warranty or repairs, and may require '
    'paid repair or mainboard replacement.</b></p>'
    '<p><b>Successful writes, complete readback and passing offline tests do not establish boot safety '
    'or stability in every mode. Name, icon and other display-resource changes also carry risks. '
    'Not every feature combination has completed physical camera acceptance.</b></p>'
    '<p><b>One-click recovery is not a complete system reinstallation and may not recover the camera. '
    'Backups, camera initialization and official updates do not guarantee recovery either. On an error, '
    'disconnect or unknown result, stop writing, preserve diagnostics and do not repeatedly start '
    'installation or recovery.</b></p>'
    '<h3 style="font-size:21px;color:#a51524;">No commercial use or profit-making</h3>'
    '<p style="font-size:18px;color:#c62828;font-weight:700;"><b>All commercial use and profit-making are prohibited. '
    'The author explicitly opposes paid flashing, paid remote installation, resale or paid bundles of the tool, '
    'paid unlocking, selling activation keys/dongles, and hardware bundles for profit. This project is provided '
    'free of charge. The author offers no paid flashing service and has not authorized anyone to offer these '
    'paid services in the author\'s name.</b></p>'
    '<h3 style="font-size:19px;color:#a51524;">Do not impersonate Sony or claim author authorization</h3>'
    '<p><b>The author has never authorized anyone to offer paid services, advertise or promise warranty coverage '
    'in the author\'s or Sony\'s official name. Do not impersonate Sony, the author or an authorized service '
    'provider. Third-party fees imply no author involvement, approval, endorsement or guarantee.</b></p>'
    '<p><b>Only operate a device you lawfully own or for which the owner has given explicit permission. '
    'Back up important data. Do not proceed if you cannot accept device damage and repair costs.</b></p>'
    '<p><b>Original project code in this distribution uses PolyForm Noncommercial License 1.0.0. '
    'Third-party and earlier licenses are retained. This statement does not exclude liability that cannot '
    'lawfully be excluded.</b></p>'
)


def terms_source():
    return DOCUMENTS[language()]


def terms_text():
    path, heading = terms_source()
    text=(ROOT/path).read_text(encoding='utf-8')
    return text[text.index(heading):]


class TermsDialog(W.QDialog):
    def __init__(self,parent=None):
        super().__init__(parent)
        path, _ = terms_source()
        self.setWindowTitle(tr('风险告知与使用声明 · 全文'))
        self.resize(760,680);self.setStyleSheet(STYLE)
        layout=W.QVBoxLayout(self)
        self.body=W.QTextBrowser()
        self.body.document().setBaseUrl(QtCore.QUrl.fromLocalFile(str(ROOT/path)))
        # Qt's CommonMark parser needs boundaries around CJK bold spans.
        self.body.setMarkdown(re.sub(r'\*\*(.+?)\*\*',r' **\1** ',terms_text()))
        self.body.setOpenExternalLinks(True)
        layout.addWidget(self.body)
        close=W.QPushButton(tr('关闭全文，返回确认'))
        close.clicked.connect(self.reject);layout.addWidget(close)


class ConsentDialog(W.QDialog):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('使用前请阅读 · A7C II Tools'))
        self.resize(760,740);self.setMinimumWidth(640);self.setStyleSheet(STYLE)
        layout=W.QVBoxLayout(self);layout.setContentsMargins(26,22,26,22);layout.setSpacing(14)
        title=W.QLabel(tr('使用前，请先了解风险'))
        title.setStyleSheet('font-size:23px;font-weight:650;');layout.addWidget(title)
        subtitle=W.QLabel(tr('非官方相机研究工具 · 每次启动均需本人确认'))
        subtitle.setProperty('hint',True);layout.addWidget(subtitle)
        # Keep all warnings readable on small screens and at high display scaling.
        self.summary=W.QTextBrowser()
        self.summary.setHtml(SUMMARY_EN if language()=='en' else SUMMARY)
        self.summary.setAccessibleName(tr('使用前必读 · 风险与免责声明'))
        layout.addWidget(self.summary,1)
        row=W.QHBoxLayout();row.setSpacing(8)
        self.agreement=W.QCheckBox(tr('我已阅读并接受'))
        self.agreement.setObjectName('disclaimerAgreement')
        row.addWidget(self.agreement)
        self.terms_link=W.QLabel('<a href="terms">'+tr('《风险告知与使用声明》')+'</a>')
        self.terms_link.setTextInteractionFlags(QtCore.Qt.TextBrowserInteraction)
        self.terms_link.linkActivated.connect(self.show_terms)
        row.addWidget(self.terms_link);row.addStretch();layout.addLayout(row)
        buttons=W.QHBoxLayout();buttons.addStretch()
        leave=W.QPushButton(tr('不同意，退出'));leave.clicked.connect(self.reject)
        buttons.addWidget(leave)
        self.continue_button=W.QPushButton(tr('接受并进入'))
        self.continue_button.setProperty('primary',True)
        self.continue_button.setEnabled(False);self.continue_button.setDefault(True)
        self.agreement.toggled.connect(self.continue_button.setEnabled)
        self.continue_button.clicked.connect(self.accept)
        buttons.addWidget(self.continue_button);layout.addLayout(buttons)

    def show_terms(self,*args):
        TermsDialog(self).exec()

    def accept(self):
        if self.agreement.isChecked():super().accept()


def require_consent():
    return ConsentDialog().exec()==W.QDialog.Accepted
