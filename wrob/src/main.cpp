#include "runtime.hpp"
#include <QApplication>
#include <QComboBox>
#include <QDialog>
#include <QDialogButtonBox>
#include <QFileDialog>
#include <QFileInfo>
#include <QFontDatabase>
#include <QHBoxLayout>
#include <QLabel>
#include <QLineEdit>
#include <QMainWindow>
#include <QPlainTextEdit>
#include <QProgressBar>
#include <QPushButton>
#include <QShortcut>
#include <QSplitter>
#include <QStatusBar>
#include <QTabWidget>
#include <QTimer>
#include <QToolBar>
#include <QUrlQuery>
#include <QVBoxLayout>
#include <QWebEngineCertificateError>
#include <QWebEngineDownloadRequest>
#include <QWebEngineHistory>
#include <QWebEngineNewWindowRequest>
#include <QWebEnginePage>
#include <QWebEnginePermission>
#include <QWebEngineProfile>
#include <QWebEngineSettings>
#include <QWebEngineView>
#include <QPointer>
#include <QTextStream>
#include <functional>

namespace {
const char *homeHtml = R"HTML(<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wrob · Start</title><style>
*{box-sizing:border-box}body{background:#101914;color:#ecf6ed;margin:0;font:16px system-ui,sans-serif}
main{max-width:860px;margin:12vh auto;padding:32px}small{color:#9ee8aa;font:13px monospace;letter-spacing:.15em}
h1{font-size:clamp(64px,13vw,130px);letter-spacing:-.095em;line-height:.9;margin:22px 0}p{color:#b2c7b8;line-height:1.6;max-width:600px}
nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:42px}
a{display:block;padding:22px;color:#e0f8e4;border:1px solid #345743;border-radius:12px;background:#192a20;text-decoration:none}
a:hover{border-color:#9ee8aa}a strong{display:block;font-size:20px;margin-bottom:8px}a span{color:#a8c4ae;font-size:13px}
</style><main><small>WROB / 0.1</small><h1>Wrob.</h1><p>A Chromium-powered browser for the WLang project. Enter a web address or search in the address bar. Open WLang Lab to experiment with the native prototype.</p>
<nav><a href="https://1devhq.github.io/WLang/"><strong>WLang</strong><span>Project website</span></a><a href="https://1devhq.github.io/WLang/showcase/"><strong>Showcases</strong><span>Language demonstrations</span></a><a href="https://github.com/1devhq/WLang"><strong>Source</strong><span>GitHub repository</span></a></nav></main></html>)HTML";

const char *style = R"CSS(
QMainWindow,QDialog {background:#111d16;color:#e9f1e9}
QWidget {color:#e9f1e9;font-size:13px}
QToolBar {background:#16241b;border:none;spacing:6px;padding:8px}
QToolButton,QPushButton {background:#203328;border:1px solid #385242;border-radius:7px;padding:7px 12px;font-weight:600}
QToolButton:hover,QPushButton:hover {border-color:#a0e8ae;background:#294034}
QToolButton:disabled,QPushButton:disabled {color:#789181}
QLineEdit,QPlainTextEdit,QComboBox {background:#0e1912;color:#e9f1e9;border:1px solid #385242;border-radius:7px;padding:8px;selection-background-color:#3f7850}
QLineEdit:focus,QPlainTextEdit:focus {border-color:#a0e8ae}
QTabWidget::pane {border:0;background:#111d16}
QTabBar::tab {background:#1a2a20;border:1px solid #293d30;padding:9px 16px;margin:2px;border-radius:7px;min-width:90px;max-width:220px}
QTabBar::tab:selected {background:#345242;color:#e4f9e7;border-color:#7cb990}
QStatusBar {background:#16241b;color:#b0c8b5}
QProgressBar {background:#16241b;border:0;max-height:3px}
QProgressBar::chunk {background:#a0e8ae}
)CSS";

class Lab final : public QDialog {
public:
    explicit Lab(QWidget *parent) : QDialog(parent) {
        setWindowTitle("Wrob · WLang Lab");
        resize(880,600);
        auto *layout = new QVBoxLayout(this);
        auto *heading = new QLabel("WLang Lab"); heading->setStyleSheet("font-size:26px;font-weight:700;");
        layout->addWidget(heading);
        auto *note = new QLabel("Native in-process prototype · single-output programs only. Local input; no website can access this evaluator.");
        note->setWordWrap(true); layout->addWidget(note);
        auto *controls = new QHBoxLayout;
        auto *language = new QComboBox; language->addItems({"WC","WCPP","WRS","WPY","WLUA"});
        auto *run = new QPushButton("Run source"); auto *reset = new QPushButton("Reset example");
        controls->addWidget(language); controls->addStretch(); controls->addWidget(reset); controls->addWidget(run); layout->addLayout(controls);
        auto *editor = new QPlainTextEdit;
        editor->setFont(QFontDatabase::systemFont(QFontDatabase::FixedFont));
        layout->addWidget(editor, 2);
        auto *preview = new QLabel("Ready");
        preview->setTextFormat(Qt::PlainText); preview->setWordWrap(true);
        preview->setAlignment(Qt::AlignCenter);
        preview->setStyleSheet("background:#203328;border:1px solid #385242;border-radius:12px;padding:18px;font-size:28px;");
        preview->setMinimumHeight(110); layout->addWidget(preview,1);
        auto *status = new QLabel; status->setWordWrap(true); layout->addWidget(status);
        const auto restore = [=] { editor->setPlainText(wrob::example(language->currentText())); };
        const auto execute = [=] {
            const auto result = wrob::execute(language->currentText(),editor->toPlainText());
            if (result.ok) { preview->setText(result.output); status->setText("Executed by Wrob's C++ runtime (no JavaScript or WASM)."); }
            else { preview->setText("Program rejected"); status->setText(result.error); }
        };
        connect(language,&QComboBox::currentTextChanged,this,[=]{restore(); execute();});
        connect(reset,&QPushButton::clicked,this,[=]{restore(); execute();});
        connect(run,&QPushButton::clicked,this,execute);
        restore(); execute();
    }
};

class Browser final : public QMainWindow {
    QWebEngineProfile *profile;
    QTabWidget *tabs;
    QLineEdit *address;
    QProgressBar *progress;
    QAction *backAction, *forwardAction, *reloadAction;
    QPointer<Lab> lab;

    QWebEngineView *current() const { return qobject_cast<QWebEngineView *>(tabs->currentWidget()); }
    static bool home(const QUrl &url) { return url == QUrl("about:blank") || url.isEmpty(); }
    void sync() {
        if (auto *v = current()) {
            address->setText(home(v->url()) ? QString() : v->url().toDisplayString());
            backAction->setEnabled(v->history()->canGoBack());
            forwardAction->setEnabled(v->history()->canGoForward());
            setWindowTitle((v->title().isEmpty() ? QStringLiteral("Start") : v->title()) + " · Wrob");
            progress->hide();
        }
    }
    void closeTab(int index) {
        if (index < 0) return;
        auto *widget = tabs->widget(index);
        tabs->removeTab(index);
        delete widget;
        if (!tabs->count()) addTab();
    }
    void go() {
        auto *v = current(); if (!v) return;
        auto input = address->text().trimmed();
        if (input.isEmpty()) { v->setHtml(homeHtml,QUrl("about:blank")); return; }
        QUrl url = QUrl::fromUserInput(input);
        const bool looksLikeAddress = input.contains("://") || input.contains('.') ||
            input.startsWith("localhost") || input == "about:blank";
        if (!looksLikeAddress || input.contains(' ')) {
            url = QUrl("https://duckduckgo.com/");
            QUrlQuery query; query.addQueryItem("q",input); url.setQuery(query);
        }
        if ((url.scheme() != "https" && url.scheme() != "http" && url != QUrl("about:blank")) || !url.isValid()) {
            statusBar()->showMessage("Enter an HTTP or HTTPS address.",4000); return;
        }
        v->load(url);
    }
    void openLab() {
        if (!lab) { lab = new Lab(this); lab->setAttribute(Qt::WA_DeleteOnClose); }
        lab->show(); lab->raise(); lab->activateWindow();
    }
    void shortcut(const QKeySequence &keys, const std::function<void()> &action) {
        auto *s = new QShortcut(keys,this); connect(s,&QShortcut::activated,this,action);
    }
public:
    Browser() {
        // Off-the-record profile: no persistent cookies/cache by default.
        // Keep Chromium sandbox and certificate verification enabled.
        profile = new QWebEngineProfile(this);
        profile->settings()->setAttribute(QWebEngineSettings::LocalContentCanAccessFileUrls,false);
        profile->settings()->setAttribute(QWebEngineSettings::LocalContentCanAccessRemoteUrls,false);
        profile->settings()->setAttribute(QWebEngineSettings::JavascriptCanOpenWindows,false);
        tabs = new QTabWidget;
        tabs->setTabsClosable(true); tabs->setMovable(true); tabs->setDocumentMode(true);
        auto *central = new QWidget;
        auto *container = new QVBoxLayout(central); container->setContentsMargins(0,0,0,0); container->setSpacing(0);
        progress = new QProgressBar; progress->setTextVisible(false); progress->setRange(0,100); progress->hide();
        container->addWidget(progress); container->addWidget(tabs,1); setCentralWidget(central);
        auto *tool = addToolBar("Navigation"); tool->setMovable(false);
        backAction = tool->addAction("←",this,[=]{if(auto *v=current())v->back();}); backAction->setToolTip("Back");
        forwardAction = tool->addAction("→",this,[=]{if(auto *v=current())v->forward();}); forwardAction->setToolTip("Forward");
        reloadAction = tool->addAction("Reload",this,[=]{if(auto *v=current())v->reload();});
        tool->addAction("Home",this,[=]{if(auto *v=current())v->setHtml(homeHtml,QUrl("about:blank"));});
        address = new QLineEdit; address->setPlaceholderText("Search or enter a web address"); address->setClearButtonEnabled(true);
        address->setSizePolicy(QSizePolicy::Expanding,QSizePolicy::Preferred); address->setAccessibleName("Address and search");
        tool->addWidget(address);
        tool->addAction("+ Tab",this,[=]{addTab();address->setFocus();});
        tool->addAction("WLang Lab",this,[=]{openLab();});
        connect(address,&QLineEdit::returnPressed,this,[=]{go();});
        connect(tabs,&QTabWidget::currentChanged,this,[=]{sync();});
        connect(tabs,&QTabWidget::tabCloseRequested,this,[=](int ix){closeTab(ix);});
        connect(profile,&QWebEngineProfile::downloadRequested,this,[=](QWebEngineDownloadRequest *request){
            auto path = QFileDialog::getSaveFileName(this,"Save download", request->suggestedFileName());
            if (path.isEmpty()) { request->cancel(); return; }
            QFileInfo info(path); request->setDownloadDirectory(info.absolutePath()); request->setDownloadFileName(info.fileName()); request->accept();
            statusBar()->showMessage("Download started: "+info.fileName(),5000);
        });
        shortcut(QKeySequence("Ctrl+L"),[=]{address->setFocus();address->selectAll();});
        shortcut(QKeySequence("Ctrl+T"),[=]{addTab();address->setFocus();});
        shortcut(QKeySequence("Ctrl+W"),[=]{closeTab(tabs->currentIndex());});
        shortcut(QKeySequence("Ctrl+R"),[=]{if(auto *v=current())v->reload();});
        shortcut(QKeySequence("Ctrl++"),[=]{if(auto*v=current())v->setZoomFactor(qMin(3.0,v->zoomFactor()+0.1));});
        shortcut(QKeySequence("Ctrl+-"),[=]{if(auto*v=current())v->setZoomFactor(qMax(0.5,v->zoomFactor()-0.1));});
        shortcut(QKeySequence("Ctrl+0"),[=]{if(auto*v=current())v->setZoomFactor(1.0);});
        resize(1280,840); addTab(); statusBar()->showMessage("Wrob 0.1 · session-only browsing");
    }
    ~Browser() override {
        // Delete pages before their profile, per Qt WebEngine lifetime rules.
        while (tabs->count()) { auto *w=tabs->widget(0); tabs->removeTab(0); delete w; }
    }
    QWebEngineView *addTab(bool loadHome = true) {
        auto *v = new QWebEngineView;
        auto *page = new QWebEnginePage(profile,v); v->setPage(page);
        const auto index = tabs->addTab(v,"Start"); tabs->setCurrentIndex(index);
        connect(page,&QWebEnginePage::permissionRequested,this,[](QWebEnginePermission request){request.deny();});
        connect(page,&QWebEnginePage::certificateError,this,[](QWebEngineCertificateError error){error.rejectCertificate();});
        connect(page,&QWebEnginePage::newWindowRequested,this,[=](QWebEngineNewWindowRequest &request){
            if(request.isUserInitiated()) request.openIn(addTab(false)->page());
        });
        connect(v,&QWebEngineView::urlChanged,this,[=](const QUrl &){if(v==current())sync();});
        connect(v,&QWebEngineView::titleChanged,this,[=](const QString &title){
            int i=tabs->indexOf(v); if(i>=0)tabs->setTabText(i,title.isEmpty()?"Untitled":title.left(45)); if(v==current())sync();
        });
        connect(v,&QWebEngineView::loadStarted,this,[=]{if(v==current()){progress->setValue(0);progress->show();}});
        connect(v,&QWebEngineView::loadProgress,this,[=](int n){if(v==current()){progress->setValue(n);progress->show();}});
        connect(v,&QWebEngineView::loadFinished,this,[=](bool ok){if(v==current()){sync();statusBar()->showMessage(ok?"Ready":"Page could not be loaded",3000);}});
        connect(v,&QWebEngineView::renderProcessTerminated,this,[=](auto,int){if(v==current())statusBar()->showMessage("Chromium renderer stopped. Reload to retry.",8000);});
        if(loadHome) v->setHtml(homeHtml,QUrl("about:blank"));
        return v;
    }
    void navigate(const QUrl &url) { if (auto *v=current()) v->load(url); }
};
} // namespace

int main(int argc, char **argv) {
    QApplication app(argc,argv);
    app.setApplicationName("Wrob"); app.setOrganizationName("1devhq");
    app.setApplicationVersion("0.1.0"); app.setStyle("Fusion"); app.setStyleSheet(style);
    if (app.arguments().contains("--smoke-test")) {
        QWebEngineProfile profile;
        QWebEngineView view;
        auto *page = new QWebEnginePage(&profile,&view); view.setPage(page);
        QObject::connect(&view,&QWebEngineView::loadFinished,&app,[&](bool ok){
            if (!ok) { app.exit(2); return; }
            page->toPlainText([&](const QString &text) {
                QTextStream(stdout) << text << '\n'; app.exit(text.contains("Wrob renderer ready") ? 0 : 3);
            });
        });
        QTimer::singleShot(15000,&app,[&]{app.exit(4);});
        view.setHtml("<!doctype html><title>Wrob test</title><h1>Wrob renderer ready</h1>");
        return app.exec();
    }
    Browser browser; browser.show();
    if (app.arguments().size() > 1) {
        auto url=QUrl::fromUserInput(app.arguments().at(1));
        if (url.scheme()=="https" || url.scheme()=="http") browser.navigate(url);
    }
    return app.exec();
}
