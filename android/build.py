import struct, zipfile, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from dex import Method, ClassDef, build

import json as _json, os as _os, sys as _sys
_CFG_PATH = _os.environ.get('APP_CONFIG') or _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'app.json')
CFG = _json.load(open(_CFG_PATH))
PKG = CFG['package']
_P = 'L' + PKG.replace('.', '/') + '/'
PR = _P + 'Pr;'
BK = _P + 'Bk;'
MAIN, BRIDGE, ALARM, UI, AW = _P + 'Main;', _P + 'Bridge;', _P + 'Alarm;', _P + 'Ui;', _P + 'Aw;'
_C = lambda k: int(CFG['colors'][k], 16)
ACT, CTX, STR, OBJ = 'Landroid/app/Activity;', 'Landroid/content/Context;', 'Ljava/lang/String;', 'Ljava/lang/Object;'
WV, WS = 'Landroid/webkit/WebView;', 'Landroid/webkit/WebSettings;'
SP, ED = 'Landroid/content/SharedPreferences;', 'Landroid/content/SharedPreferences$Editor;'
TTS, PI, INTENT = 'Landroid/speech/tts/TextToSpeech;', 'Landroid/app/PendingIntent;', 'Landroid/content/Intent;'
NM, NB, CAL, AM = 'Landroid/app/NotificationManager;', 'Landroid/app/Notification$Builder;', 'Ljava/util/Calendar;', 'Landroid/app/AlarmManager;'
PUB, PRIV, STAT, CTOR = 0x1, 0x2, 0x8, 0x10000
s32 = lambda x: x - (1 << 32) if x >= 1 << 31 else x

def prefs(dst, ctx):  # dst = ctx.getSharedPreferences("sw", 0)
    return [('const-string', 'v1', 'sw'), ('const/4', 'v2', 0),
            ('invoke-virtual', [ctx, 'v1', 'v2'], CTX + '->getSharedPreferences(Ljava/lang/String;I)' + SP),
            ('move-result-object', dst)]

main = ClassDef(MAIN, ACT, fields=[(MAIN + '->w:' + WV, PUB), (MAIN + '->f:Landroid/widget/FrameLayout;', PUB)], methods=[
    Method(MAIN + '-><init>()V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], ACT + '-><init>()V'), ('return-void',)]),
    Method(MAIN + '->onCreate(Landroid/os/Bundle;)V', PUB, 5, [
        ('invoke-super', ['p0', 'p1'], ACT + '->onCreate(Landroid/os/Bundle;)V'),
        ('const/4', 'v0', 1),
        ('invoke-virtual', ['p0', 'v0'], ACT + '->requestWindowFeature(I)Z'),
        ('invoke-virtual', ['p0'], ACT + '->getWindow()Landroid/view/Window;'),
        ('move-result-object', 'v1'),
        ('const', 'v2', s32(_C('statusLight'))),
        ('invoke-virtual', ['v1', 'v2'], 'Landroid/view/Window;->setStatusBarColor(I)V'),
        ('new-instance', 'v0', WV),
        ('invoke-direct', ['v0', 'p0'], WV + '-><init>(' + CTX + ')V'),
        ('iput-object', 'v0', 'p0', MAIN + '->w:' + WV),
        ('const', 'v4', s32(_C('bgLight'))),
        ('invoke-virtual', ['p0'], ACT + '->getResources()Landroid/content/res/Resources;'), ('move-result-object', 'v2'),
        ('invoke-virtual', ['v2'], 'Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;'), ('move-result-object', 'v2'),
        ('iget', 'v2', 'v2', 'Landroid/content/res/Configuration;->uiMode:I'),
        ('and-int/lit8', 'v2', 'v2', 0x30),
        ('const/16', 'v3', 0x20),
        ('if-ne', 'v2', 'v3', ':light'),
        ('const', 'v4', s32(_C('bgDark'))),
        (':light',),
        ('invoke-virtual', ['v0', 'v4'], WV + '->setBackgroundColor(I)V'),
        ('new-instance', 'v1', 'Landroid/webkit/WebViewClient;'),
        ('invoke-direct', ['v1'], 'Landroid/webkit/WebViewClient;-><init>()V'),
        ('invoke-virtual', ['v0', 'v1'], WV + '->setWebViewClient(Landroid/webkit/WebViewClient;)V'),
        ('invoke-virtual', ['v0'], WV + '->getSettings()' + WS),
        ('move-result-object', 'v1'),
        ('const/4', 'v2', 1),
        ('invoke-virtual', ['v1', 'v2'], WS + '->setJavaScriptEnabled(Z)V'),
        ('invoke-virtual', ['v1', 'v2'], WS + '->setDomStorageEnabled(Z)V'),
        ('const/4', 'v3', 0),
        ('invoke-virtual', ['v1', 'v3'], WS + '->setMediaPlaybackRequiresUserGesture(Z)V'),
        ('new-instance', 'v1', BRIDGE),
        ('invoke-direct', ['v1', 'p0'], BRIDGE + '-><init>(' + CTX + ')V'),
        ('const-string', 'v2', 'Android'),
        ('invoke-virtual', ['v0', 'v1', 'v2'], WV + '->addJavascriptInterface(' + OBJ + STR + ')V'),
        ('const-string', 'v1', 'file:///android_asset/index.html'),
        ('invoke-virtual', ['v0', 'v1'], WV + '->loadUrl(' + STR + ')V'),
        ('new-instance', 'v2', 'Landroid/widget/FrameLayout;'),
        ('invoke-direct', ['v2', 'p0'], 'Landroid/widget/FrameLayout;-><init>(' + CTX + ')V'),
        ('const/4', 'v3', 1),
        ('invoke-virtual', ['v2', 'v3'], 'Landroid/view/View;->setFitsSystemWindows(Z)V'),
        ('invoke-virtual', ['v2', 'v4'], 'Landroid/view/View;->setBackgroundColor(I)V'),
        ('invoke-virtual', ['v2', 'v0'], 'Landroid/view/ViewGroup;->addView(Landroid/view/View;)V'),
        ('iput-object', 'v2', 'p0', MAIN + '->f:Landroid/widget/FrameLayout;'),
        ('invoke-virtual', ['p0', 'v2'], ACT + '->setContentView(Landroid/view/View;)V'),
        ('invoke-static', ['p0'], ALARM + '->channel(' + CTX + ')V'),
        ('sget', 'v0', 'Landroid/os/Build$VERSION;->SDK_INT:I'),
        ('const/16', 'v1', 33),
        ('if-lt', 'v0', 'v1', ':nb'),
        ('invoke-virtual', ['p0'], ACT + '->getOnBackInvokedDispatcher()Landroid/window/OnBackInvokedDispatcher;'), ('move-result-object', 'v0'),
        ('new-instance', 'v1', BK),
        ('invoke-direct', ['v1', 'p0'], BK + '-><init>(' + MAIN + ')V'),
        ('const/4', 'v2', 0),
        ('invoke-interface', ['v0', 'v2', 'v1'], 'Landroid/window/OnBackInvokedDispatcher;->registerOnBackInvokedCallback(ILandroid/window/OnBackInvokedCallback;)V'),
        (':nb',),
        ('return-void',)]),
    Method(MAIN + '->onBackPressed()V', PUB, 2, [
        ('iget-object', 'v0', 'p0', MAIN + '->w:' + WV),
        ('invoke-virtual', ['v0'], WV + '->canGoBack()Z'),
        ('move-result', 'v1'),
        ('if-eqz', 'v1', ':up'),
        ('invoke-virtual', ['v0'], WV + '->goBack()V'),
        ('return-void',),
        (':up',),
        ('invoke-super', ['p0'], ACT + '->onBackPressed()V'),
        ('return-void',)]),
])

def edit_put(key_reg_code, put):  # helper not used
    pass

bridge = ClassDef(BRIDGE, OBJ, interfaces=['Landroid/speech/tts/TextToSpeech$OnInitListener;'],
    fields=[(BRIDGE + '->c:' + CTX, PRIV), (BRIDGE + '->t:' + TTS, PRIV)], methods=[
    Method(BRIDGE + '-><init>(' + CTX + ')V', PUB | CTOR, 1, [
        ('invoke-direct', ['p0'], OBJ + '-><init>()V'),
        ('iput-object', 'p1', 'p0', BRIDGE + '->c:' + CTX),
        ('new-instance', 'v0', TTS),
        ('invoke-direct', ['v0', 'p1', 'p0'], TTS + '-><init>(' + CTX + 'Landroid/speech/tts/TextToSpeech$OnInitListener;)V'),
        ('iput-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('return-void',)]),
    Method(BRIDGE + '->onInit(I)V', PUB, 0, [('return-void',)]),
    Method(BRIDGE + '->speak(' + STR + ')V', PUB, 4, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('const', 'v1', 0x3f59999a),  # 0.85f
        ('invoke-virtual', ['v0', 'v1'], TTS + '->setSpeechRate(F)I'),
        ('const/4', 'v1', 0), ('const/4', 'v2', 0), ('const-string', 'v3', 'u'),
        ('invoke-virtual', ['v0', 'p1', 'v1', 'v2', 'v3'], TTS + '->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;' + STR + ')I'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->stopSpeak()V', PUB, 1, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('invoke-virtual', ['v0'], TTS + '->stop()I'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->setReminder(II)V', PUB, 4, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX)] + prefs('v0', 'v0') + [
        ('invoke-interface', ['v0'], SP + '->edit()' + ED), ('move-result-object', 'v0'),
        ('const-string', 'v1', 'on'), ('const/4', 'v2', 1),
        ('invoke-interface', ['v0', 'v1', 'v2'], ED + '->putBoolean(' + STR + 'Z)' + ED),
        ('const-string', 'v1', 'h'),
        ('invoke-interface', ['v0', 'v1', 'p1'], ED + '->putInt(' + STR + 'I)' + ED),
        ('const-string', 'v1', 'm'),
        ('invoke-interface', ['v0', 'v1', 'p2'], ED + '->putInt(' + STR + 'I)' + ED),
        ('invoke-interface', ['v0'], ED + '->commit()Z'),
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('invoke-static', ['v0'], ALARM + '->schedule(' + CTX + ')V'),
        ('sget', 'v1', 'Landroid/os/Build$VERSION;->SDK_INT:I'),
        ('const/16', 'v2', 33),
        ('if-lt', 'v1', 'v2', ':np'),
        ('check-cast', 'v0', ACT),
        ('new-instance', 'v1', PR),
        ('invoke-direct', ['v1', 'v0'], PR + '-><init>(' + ACT + ')V'),
        ('invoke-virtual', ['v0', 'v1'], ACT + '->runOnUiThread(Ljava/lang/Runnable;)V'),
        (':np',),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->cancelReminder()V', PUB, 3, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX)] + prefs('v0', 'v0') + [
        ('invoke-interface', ['v0'], SP + '->edit()' + ED), ('move-result-object', 'v0'),
        ('const-string', 'v1', 'on'), ('const/4', 'v2', 0),
        ('invoke-interface', ['v0', 'v1', 'v2'], ED + '->putBoolean(' + STR + 'Z)' + ED),
        ('invoke-interface', ['v0'], ED + '->commit()Z'),
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('invoke-static', ['v0'], ALARM + '->cancel(' + CTX + ')V'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->getReminder()I', PUB, 6, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX)] + prefs('v0', 'v0') + [
        ('const-string', 'v1', 'on'), ('const/4', 'v2', 0),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getBoolean(' + STR + 'Z)Z'), ('move-result', 'v3'),
        ('const-string', 'v1', 'h'), ('const/4', 'v2', 7),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getInt(' + STR + 'I)I'), ('move-result', 'v4'),
        ('const-string', 'v1', 'm'), ('const/16', 'v2', 30),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getInt(' + STR + 'I)I'), ('move-result', 'v5'),
        ('const/4', 'v0', 0),
        ('if-eqz', 'v3', ':off'),
        ('const/16', 'v0', 10000),
        (':off',),
        ('mul-int/lit8', 'v4', 'v4', 100),
        ('add-int/2addr', 'v0', 'v4'),
        ('add-int/2addr', 'v0', 'v5'),
        ('return', 'v0')], annotated=True),
    Method(BRIDGE + '->setDay(' + STR + STR + ')V', PUB, 3, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX)] + prefs('v0', 'v0') + [
        ('invoke-interface', ['v0'], SP + '->edit()' + ED), ('move-result-object', 'v0'),
        ('invoke-interface', ['v0', 'p1', 'p2'], ED + '->putString(' + STR + STR + ')' + ED),
        ('invoke-interface', ['v0'], ED + '->apply()V'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->getUiMode()I', PUB, 1, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('invoke-virtual', ['v0'], CTX + '->getResources()Landroid/content/res/Resources;'), ('move-result-object', 'v0'),
        ('invoke-virtual', ['v0'], 'Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;'), ('move-result-object', 'v0'),
        ('iget', 'v0', 'v0', 'Landroid/content/res/Configuration;->uiMode:I'),
        ('and-int/lit8', 'v0', 'v0', 0x30),
        ('return', 'v0')], annotated=True),
    Method(BRIDGE + '->setBar(I)V', PUB, 2, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('check-cast', 'v0', ACT),
        ('new-instance', 'v1', UI),
        ('invoke-direct', ['v1', 'v0', 'p1'], UI + '-><init>(' + ACT + 'I)V'),
        ('invoke-virtual', ['v0', 'v1'], ACT + '->runOnUiThread(Ljava/lang/Runnable;)V'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->openUrl(' + STR + ')V', PUB, 3, [
        ('new-instance', 'v0', INTENT),
        ('const-string', 'v1', 'android.intent.action.VIEW'),
        ('invoke-static', ['p1'], 'Landroid/net/Uri;->parse(' + STR + ')Landroid/net/Uri;'), ('move-result-object', 'v2'),
        ('invoke-direct', ['v0', 'v1', 'v2'], INTENT + '-><init>(' + STR + 'Landroid/net/Uri;)V'),
        ('const/high16', 'v1', 0x10000000),
        ('invoke-virtual', ['v0', 'v1'], INTENT + '->addFlags(I)' + INTENT),
        ('iget-object', 'v1', 'p0', BRIDGE + '->c:' + CTX),
        ('invoke-virtual', ['v1', 'v0'], CTX + '->startActivity(' + INTENT + ')V'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->getVoices()' + STR, PUB, 4, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('invoke-virtual', ['v0'], TTS + '->getVoices()Ljava/util/Set;'), ('move-result-object', 'v0'),
        ('new-instance', 'v1', 'Ljava/lang/StringBuilder;'),
        ('invoke-direct', ['v1'], 'Ljava/lang/StringBuilder;-><init>()V'),
        ('if-eqz', 'v0', ':done'),
        ('invoke-interface', ['v0'], 'Ljava/util/Set;->iterator()Ljava/util/Iterator;'), ('move-result-object', 'v0'),
        ('invoke-interface', ['v0'], 'Ljava/util/Iterator;->hasNext()Z'), ('move-result', 'v2'),
        ('if-eqz', 'v2', ':done'),
        (':body',),
        ('invoke-interface', ['v0'], 'Ljava/util/Iterator;->next()' + OBJ), ('move-result-object', 'v2'),
        ('check-cast', 'v2', 'Landroid/speech/tts/Voice;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->getName()' + STR), ('move-result-object', 'v3'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('const-string', 'v3', '|'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->getLocale()Ljava/util/Locale;'), ('move-result-object', 'v3'),
        ('invoke-virtual', ['v3'], 'Ljava/util/Locale;->toLanguageTag()' + STR), ('move-result-object', 'v3'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('const-string', 'v3', '|'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->getQuality()I'), ('move-result', 'v3'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;'),
        ('const-string', 'v3', '|'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->isNetworkConnectionRequired()Z'), ('move-result', 'v3'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;'),
        ('const-string', 'v3', '|'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->getFeatures()Ljava/util/Set;'), ('move-result-object', 'v3'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + OBJ + ')Ljava/lang/StringBuilder;'),
        ('const-string', 'v3', '\n'),
        ('invoke-virtual', ['v1', 'v3'], 'Ljava/lang/StringBuilder;->append(' + STR + ')Ljava/lang/StringBuilder;'),
        ('invoke-interface', ['v0'], 'Ljava/util/Iterator;->hasNext()Z'), ('move-result', 'v2'),
        ('if-nez', 'v2', ':body'),
        (':done',),
        ('invoke-virtual', ['v1'], 'Ljava/lang/StringBuilder;->toString()' + STR), ('move-result-object', 'v0'),
        ('return-object', 'v0')], annotated=True),
    Method(BRIDGE + '->setVoice(' + STR + ')Z', PUB, 4, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('invoke-virtual', ['v0'], TTS + '->getVoices()Ljava/util/Set;'), ('move-result-object', 'v1'),
        ('if-eqz', 'v1', ':no'),
        ('invoke-interface', ['v1'], 'Ljava/util/Set;->iterator()Ljava/util/Iterator;'), ('move-result-object', 'v1'),
        (':loop',),
        ('invoke-interface', ['v1'], 'Ljava/util/Iterator;->hasNext()Z'), ('move-result', 'v2'),
        ('if-eqz', 'v2', ':no'),
        ('invoke-interface', ['v1'], 'Ljava/util/Iterator;->next()' + OBJ), ('move-result-object', 'v2'),
        ('check-cast', 'v2', 'Landroid/speech/tts/Voice;'),
        ('invoke-virtual', ['v2'], 'Landroid/speech/tts/Voice;->getName()' + STR), ('move-result-object', 'v3'),
        ('invoke-virtual', ['v3', 'p1'], STR + '->equals(' + OBJ + ')Z'), ('move-result', 'v3'),
        ('if-eqz', 'v3', ':loop'),
        ('invoke-virtual', ['v0', 'v2'], TTS + '->setVoice(Landroid/speech/tts/Voice;)I'),
        ('const/4', 'v0', 1), ('return', 'v0'),
        (':no',),
        ('const/4', 'v0', 0), ('return', 'v0')], annotated=True),
    Method(BRIDGE + '->speakWith(' + STR + 'FFI)V', PUB, 4, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('invoke-virtual', ['v0', 'p2'], TTS + '->setSpeechRate(F)I'),
        ('invoke-virtual', ['v0', 'p3'], TTS + '->setPitch(F)I'),
        ('const/4', 'v2', 0), ('const-string', 'v3', 'u'),
        ('invoke-virtual', ['v0', 'p1', 'p4', 'v2', 'v3'], TTS + '->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;' + STR + ')I'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->pause(J)V', PUB, 3, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->t:' + TTS),
        ('const/4', 'v1', 1), ('const-string', 'v2', 'p'),
        ('invoke-virtual', ['v0', 'p1', 'p2', 'v1', 'v2'], TTS + '->playSilentUtterance(JI' + STR + ')I'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->keepAwake(I)V', PUB, 2, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('check-cast', 'v0', ACT),
        ('new-instance', 'v1', AW),
        ('invoke-direct', ['v1', 'v0', 'p1'], AW + '-><init>(' + ACT + 'I)V'),
        ('invoke-virtual', ['v0', 'v1'], ACT + '->runOnUiThread(Ljava/lang/Runnable;)V'),
        ('return-void',)], annotated=True),
    Method(BRIDGE + '->test()V', PUB, 1, [
        ('iget-object', 'v0', 'p0', BRIDGE + '->c:' + CTX),
        ('invoke-static', ['v0'], ALARM + '->show(' + CTX + ')V'),
        ('return-void',)], annotated=True),
])

ui = ClassDef(UI, OBJ, interfaces=['Ljava/lang/Runnable;'],
    fields=[(UI + '->a:' + ACT, PRIV), (UI + '->c:I', PRIV)], methods=[
    Method(UI + '-><init>(' + ACT + 'I)V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], OBJ + '-><init>()V'),
        ('iput-object', 'p1', 'p0', UI + '->a:' + ACT),
        ('iput', 'p2', 'p0', UI + '->c:I'),
        ('return-void',)]),
    Method(UI + '->run()V', PUB, 5, [
        ('iget-object', 'v0', 'p0', UI + '->a:' + ACT),
        ('invoke-virtual', ['v0'], ACT + '->getWindow()Landroid/view/Window;'), ('move-result-object', 'v0'),
        ('iget', 'v1', 'p0', UI + '->c:I'),
        ('invoke-virtual', ['v0', 'v1'], 'Landroid/view/Window;->setStatusBarColor(I)V'),
        ('invoke-virtual', ['v0', 'v1'], 'Landroid/view/Window;->setNavigationBarColor(I)V'),
        ('iget-object', 'v2', 'p0', UI + '->a:' + ACT),
        ('check-cast', 'v2', MAIN),
        ('iget-object', 'v2', 'v2', MAIN + '->f:Landroid/widget/FrameLayout;'),
        ('invoke-virtual', ['v2', 'v1'], 'Landroid/view/View;->setBackgroundColor(I)V'),
        ('const/4', 'v3', 0),
        ('const', 'v4', s32(0xff808080)),
        ('if-le', 'v1', 'v4', ':dk'),
        ('const/16', 'v3', 0x2010),
        (':dk',),
        ('invoke-virtual', ['v0'], 'Landroid/view/Window;->getDecorView()Landroid/view/View;'), ('move-result-object', 'v2'),
        ('invoke-virtual', ['v2', 'v3'], 'Landroid/view/View;->setSystemUiVisibility(I)V'),
        ('sget', 'v2', 'Landroid/os/Build$VERSION;->SDK_INT:I'),
        ('const/16', 'v4', 30),
        ('if-lt', 'v2', 'v4', ':end'),
        ('invoke-virtual', ['v0'], 'Landroid/view/Window;->getInsetsController()Landroid/view/WindowInsetsController;'), ('move-result-object', 'v0'),
        ('if-eqz', 'v0', ':end'),
        ('const/4', 'v1', 0),
        ('if-eqz', 'v3', ':ap'),
        ('const/16', 'v1', 24),
        (':ap',),
        ('const/16', 'v2', 24),
        ('invoke-interface', ['v0', 'v1', 'v2'], 'Landroid/view/WindowInsetsController;->setSystemBarsAppearance(II)V'),
        (':end',),
        ('return-void',)]),
])

pr = ClassDef(PR, OBJ, interfaces=['Ljava/lang/Runnable;'],
    fields=[(PR + '->a:' + ACT, PRIV)], methods=[
    Method(PR + '-><init>(' + ACT + ')V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], OBJ + '-><init>()V'),
        ('iput-object', 'p1', 'p0', PR + '->a:' + ACT),
        ('return-void',)]),
    Method(PR + '->run()V', PUB, 4, [
        ('iget-object', 'v0', 'p0', PR + '->a:' + ACT),
        ('const/4', 'v1', 1),
        ('new-array', 'v1', 'v1', '[Ljava/lang/String;'),
        ('const-string', 'v2', 'android.permission.POST_NOTIFICATIONS'),
        ('const/4', 'v3', 0),
        ('aput-object', 'v2', 'v1', 'v3'),
        ('const/4', 'v2', 1),
        ('invoke-virtual', ['v0', 'v1', 'v2'], ACT + '->requestPermissions([Ljava/lang/String;I)V'),
        ('return-void',)]),
])

bk = ClassDef(BK, OBJ, interfaces=['Landroid/window/OnBackInvokedCallback;'],
    fields=[(BK + '->m:' + MAIN, PRIV)], methods=[
    Method(BK + '-><init>(' + MAIN + ')V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], OBJ + '-><init>()V'),
        ('iput-object', 'p1', 'p0', BK + '->m:' + MAIN),
        ('return-void',)]),
    Method(BK + '->onBackInvoked()V', PUB, 2, [
        ('iget-object', 'v0', 'p0', BK + '->m:' + MAIN),
        ('iget-object', 'v1', 'v0', MAIN + '->w:' + WV),
        ('invoke-virtual', ['v1'], WV + '->canGoBack()Z'),
        ('move-result', 'v1'),
        ('if-eqz', 'v1', ':fin'),
        ('iget-object', 'v1', 'v0', MAIN + '->w:' + WV),
        ('invoke-virtual', ['v1'], WV + '->goBack()V'),
        ('return-void',),
        (':fin',),
        ('invoke-virtual', ['v0'], ACT + '->finish()V'),
        ('return-void',)]),
])

aw = ClassDef(AW, OBJ, interfaces=['Ljava/lang/Runnable;'],
    fields=[(AW + '->a:' + ACT, PRIV), (AW + '->f:I', PRIV)], methods=[
    Method(AW + '-><init>(' + ACT + 'I)V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], OBJ + '-><init>()V'),
        ('iput-object', 'p1', 'p0', AW + '->a:' + ACT),
        ('iput', 'p2', 'p0', AW + '->f:I'),
        ('return-void',)]),
    Method(AW + '->run()V', PUB, 3, [
        ('iget-object', 'v0', 'p0', AW + '->a:' + ACT),
        ('invoke-virtual', ['v0'], ACT + '->getWindow()Landroid/view/Window;'), ('move-result-object', 'v0'),
        ('iget', 'v1', 'p0', AW + '->f:I'),
        ('const/16', 'v2', 0x80),
        ('if-eqz', 'v1', ':off'),
        ('invoke-virtual', ['v0', 'v2'], 'Landroid/view/Window;->addFlags(I)V'),
        ('return-void',),
        (':off',),
        ('invoke-virtual', ['v0', 'v2'], 'Landroid/view/Window;->clearFlags(I)V'),
        ('return-void',)]),
])

alarm = ClassDef(ALARM, 'Landroid/content/BroadcastReceiver;', methods=[
    Method(ALARM + '-><init>()V', PUB | CTOR, 0, [
        ('invoke-direct', ['p0'], 'Landroid/content/BroadcastReceiver;-><init>()V'), ('return-void',)]),
    Method(ALARM + '->onReceive(' + CTX + INTENT + ')V', PUB, 2, [
        ('invoke-virtual', ['p2'], INTENT + '->getAction()' + STR), ('move-result-object', 'v0'),
        ('const-string', 'v1', 'android.intent.action.BOOT_COMPLETED'),
        ('invoke-virtual', ['v1', 'v0'], STR + '->equals(' + OBJ + ')Z'), ('move-result', 'v0'),
        ('if-nez', 'v0', ':sched'),
        ('invoke-static', ['p1'], ALARM + '->show(' + CTX + ')V'),
        (':sched',),
        ('invoke-static', ['p1'], ALARM + '->schedule(' + CTX + ')V'),
        ('return-void',)]),
    Method(ALARM + '->channel(' + CTX + ')V', PUB | STAT, 5, [
        ('const-string', 'v0', 'notification'),
        ('invoke-virtual', ['p0', 'v0'], CTX + '->getSystemService(' + STR + ')' + OBJ), ('move-result-object', 'v0'),
        ('check-cast', 'v0', NM),
        ('new-instance', 'v1', 'Landroid/app/NotificationChannel;'),
        ('const-string', 'v2', 'daily'), ('const-string', 'v3', 'Daily reminder'), ('const/4', 'v4', 3),
        ('invoke-direct', ['v1', 'v2', 'v3', 'v4'], 'Landroid/app/NotificationChannel;-><init>(' + STR + 'Ljava/lang/CharSequence;I)V'),
        ('invoke-virtual', ['v0', 'v1'], NM + '->createNotificationChannel(Landroid/app/NotificationChannel;)V'),
        ('return-void',)]),
    Method(ALARM + '->pi(' + CTX + ')' + PI, PUB | STAT, 3, [
        ('new-instance', 'v0', INTENT), ('const-class', 'v1', ALARM),
        ('invoke-direct', ['v0', 'p0', 'v1'], INTENT + '-><init>(' + CTX + 'Ljava/lang/Class;)V'),
        ('const/4', 'v1', 0), ('const/high16', 'v2', 0x0C000000),
        ('invoke-static', ['p0', 'v1', 'v0', 'v2'], PI + '->getBroadcast(' + CTX + 'I' + INTENT + 'I)' + PI),
        ('move-result-object', 'v0'), ('return-object', 'v0')]),
    Method(ALARM + '->schedule(' + CTX + ')V', PUB | STAT, 10,
        prefs('v0', 'p0') + [
        ('const-string', 'v1', 'on'), ('const/4', 'v2', 0),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getBoolean(' + STR + 'Z)Z'), ('move-result', 'v1'),
        ('if-eqz', 'v1', ':off'),
        ('const-string', 'v1', 'h'), ('const/4', 'v2', 7),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getInt(' + STR + 'I)I'), ('move-result', 'v3'),
        ('const-string', 'v1', 'm'), ('const/16', 'v2', 30),
        ('invoke-interface', ['v0', 'v1', 'v2'], SP + '->getInt(' + STR + 'I)I'), ('move-result', 'v4'),
        ('invoke-static', [], CAL + '->getInstance()' + CAL), ('move-result-object', 'v5'),
        ('const/16', 'v1', 11), ('invoke-virtual', ['v5', 'v1', 'v3'], CAL + '->set(II)V'),
        ('const/16', 'v1', 12), ('invoke-virtual', ['v5', 'v1', 'v4'], CAL + '->set(II)V'),
        ('const/16', 'v1', 13), ('const/4', 'v2', 0), ('invoke-virtual', ['v5', 'v1', 'v2'], CAL + '->set(II)V'),
        ('const/16', 'v1', 14), ('invoke-virtual', ['v5', 'v1', 'v2'], CAL + '->set(II)V'),
        ('invoke-virtual', ['v5'], CAL + '->getTimeInMillis()J'), ('move-result-wide', 'v6'),
        ('invoke-static', [], 'Ljava/lang/System;->currentTimeMillis()J'), ('move-result-wide', 'v8'),
        ('cmp-long', 'v1', 'v6', 'v8'),
        ('if-gtz', 'v1', ':ok'),
        ('const/4', 'v1', 5), ('const/4', 'v2', 1),
        ('invoke-virtual', ['v5', 'v1', 'v2'], CAL + '->add(II)V'),
        ('invoke-virtual', ['v5'], CAL + '->getTimeInMillis()J'), ('move-result-wide', 'v6'),
        (':ok',),
        ('const-string', 'v1', 'alarm'),
        ('invoke-virtual', ['p0', 'v1'], CTX + '->getSystemService(' + STR + ')' + OBJ), ('move-result-object', 'v1'),
        ('check-cast', 'v1', AM),
        ('invoke-static', ['p0'], ALARM + '->pi(' + CTX + ')' + PI), ('move-result-object', 'v2'),
        ('const/4', 'v0', 0),
        ('invoke-virtual', ['v1', 'v0', 'v6', 'v7', 'v2'], AM + '->setAndAllowWhileIdle(IJ' + PI + ')V'),
        ('return-void',),
        (':off',),
        ('invoke-static', ['p0'], ALARM + '->cancel(' + CTX + ')V'),
        ('return-void',)]),
    Method(ALARM + '->cancel(' + CTX + ')V', PUB | STAT, 2, [
        ('const-string', 'v0', 'alarm'),
        ('invoke-virtual', ['p0', 'v0'], CTX + '->getSystemService(' + STR + ')' + OBJ), ('move-result-object', 'v0'),
        ('check-cast', 'v0', AM),
        ('invoke-static', ['p0'], ALARM + '->pi(' + CTX + ')' + PI), ('move-result-object', 'v1'),
        ('invoke-virtual', ['v0', 'v1'], AM + '->cancel(' + PI + ')V'),
        ('return-void',)]),
    Method(ALARM + '->show(' + CTX + ')V', PUB | STAT, 7,
        [('invoke-static', ['p0'], ALARM + '->channel(' + CTX + ')V')] + prefs('v0', 'p0') + [
        ('new-instance', 'v1', 'Ljava/text/SimpleDateFormat;'),
        ('const-string', 'v2', 'yyyy-MM-dd'),
        ('sget-object', 'v3', 'Ljava/util/Locale;->US:Ljava/util/Locale;'),
        ('invoke-direct', ['v1', 'v2', 'v3'], 'Ljava/text/SimpleDateFormat;-><init>(' + STR + 'Ljava/util/Locale;)V'),
        ('new-instance', 'v2', 'Ljava/util/Date;'),
        ('invoke-direct', ['v2'], 'Ljava/util/Date;-><init>()V'),
        ('invoke-virtual', ['v1', 'v2'], 'Ljava/text/DateFormat;->format(Ljava/util/Date;)' + STR), ('move-result-object', 'v2'),
        ('const-string', 'v3', 'A few quiet minutes are waiting for you.'),
        ('invoke-interface', ['v0', 'v2', 'v3'], SP + '->getString(' + STR + STR + ')' + STR), ('move-result-object', 'v3'),
        ('sget-object', 'v1', 'Landroid/graphics/Bitmap$Config;->ARGB_8888:Landroid/graphics/Bitmap$Config;'),
        ('const/16', 'v0', 96),
        ('invoke-static', ['v0', 'v0', 'v1'], 'Landroid/graphics/Bitmap;->createBitmap(IILandroid/graphics/Bitmap$Config;)Landroid/graphics/Bitmap;'),
        ('move-result-object', 'v4'),
        ('new-instance', 'v5', 'Landroid/graphics/Canvas;'),
        ('invoke-direct', ['v5', 'v4'], 'Landroid/graphics/Canvas;-><init>(Landroid/graphics/Bitmap;)V'),
        ('new-instance', 'v6', 'Landroid/graphics/Paint;'),
        ('const/4', 'v0', 1),
        ('invoke-direct', ['v6', 'v0'], 'Landroid/graphics/Paint;-><init>(I)V'),
        ('const/4', 'v0', -1),
        ('invoke-virtual', ['v6', 'v0'], 'Landroid/graphics/Paint;->setColor(I)V'),
        ('const/high16', 'v0', 0x42400000),  # 48f
        ('const/high16', 'v1', 0x42200000),  # 40f
        ('invoke-virtual', ['v5', 'v0', 'v0', 'v1', 'v6'], 'Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V'),
        ('invoke-static', ['v4'], 'Landroid/graphics/drawable/Icon;->createWithBitmap(Landroid/graphics/Bitmap;)Landroid/graphics/drawable/Icon;'),
        ('move-result-object', 'v4'),
        ('new-instance', 'v5', INTENT), ('const-class', 'v0', MAIN),
        ('invoke-direct', ['v5', 'p0', 'v0'], INTENT + '-><init>(' + CTX + 'Ljava/lang/Class;)V'),
        ('const/4', 'v0', 1), ('const/high16', 'v1', 0x0C000000),
        ('invoke-static', ['p0', 'v0', 'v5', 'v1'], PI + '->getActivity(' + CTX + 'I' + INTENT + 'I)' + PI),
        ('move-result-object', 'v5'),
        ('new-instance', 'v6', NB), ('const-string', 'v0', 'daily'),
        ('invoke-direct', ['v6', 'p0', 'v0'], NB + '-><init>(' + CTX + STR + ')V'),
        ('invoke-virtual', ['v6', 'v4'], NB + '->setSmallIcon(Landroid/graphics/drawable/Icon;)' + NB),
        ('const-string', 'v0', CFG['label']),
        ('invoke-virtual', ['v6', 'v0'], NB + '->setContentTitle(Ljava/lang/CharSequence;)' + NB),
        ('invoke-virtual', ['v6', 'v3'], NB + '->setContentText(Ljava/lang/CharSequence;)' + NB),
        ('invoke-virtual', ['v6', 'v5'], NB + '->setContentIntent(' + PI + ')' + NB),
        ('const/4', 'v0', 1),
        ('invoke-virtual', ['v6', 'v0'], NB + '->setAutoCancel(Z)' + NB),
        ('const', 'v0', s32(_C('notification'))),
        ('invoke-virtual', ['v6', 'v0'], NB + '->setColor(I)' + NB),
        ('invoke-virtual', ['v6'], NB + '->build()Landroid/app/Notification;'), ('move-result-object', 'v6'),
        ('const-string', 'v0', 'notification'),
        ('invoke-virtual', ['p0', 'v0'], CTX + '->getSystemService(' + STR + ')' + OBJ), ('move-result-object', 'v0'),
        ('check-cast', 'v0', NM),
        ('const/4', 'v1', 1),
        ('invoke-virtual', ['v0', 'v1', 'v6'], NM + '->notify(ILandroid/app/Notification;)V'),
        ('return-void',)]),
])

# ---------------- binary XML (manifest) ----------------
ANDROID_NS = 'http://schemas.android.com/apk/res/android'
ATTR = {'windowSoftInputMode': 0x0101022b, 'theme': 0x01010000, 'label': 0x01010001, 'icon': 0x01010002, 'name': 0x01010003, 'exported': 0x01010010,
        'configChanges': 0x0101001f, 'minSdkVersion': 0x0101020c, 'versionCode': 0x0101021b, 'versionName': 0x0101021c,
        'targetSdkVersion': 0x01010270, 'allowBackup': 0x01010280}

def strpool(strings):
    offs, body = [], bytearray()
    for s in strings:
        offs.append(len(body)); u = s.encode('utf-16-le')
        body += struct.pack('<H', len(s)) + u + b'\0\0'
    while len(body) % 4: body += b'\0'
    hdr = 0x1c; start = hdr + 4 * len(strings)
    return struct.pack('<HHIIIIII', 0x0001, hdr, start + len(body), len(strings), 0, 0, start, 0) + struct.pack('<%dI' % len(strings), *offs) + body

def axml(root):
    # root: (tag, [(ns?, name, type, value)], children)
    res_names, other = [], []
    def walk(e):
        tag, attrs, kids = e
        for a in attrs:
            if a[0] and a[1] not in res_names: res_names.append(a[1])
            elif not a[0] and a[1] not in other: other.append(a[1])
            if a[2] == 'str' and a[3] not in other: other.append(a[3])
        if tag not in other: other.append(tag)
        for k in kids: walk(k)
    walk(root)
    res_names.sort(key=lambda n: ATTR[n])
    for x in ('android', ANDROID_NS):
        if x not in other: other.append(x)
    strings = res_names + [s for s in other if s not in res_names]
    si = {s: i for i, s in enumerate(strings)}
    out = bytearray(strpool(strings))
    out += struct.pack('<HHI', 0x0180, 8, 8 + 4 * len(res_names)) + b''.join(struct.pack('<I', ATTR[n]) for n in res_names)
    NONE = 0xffffffff
    out += struct.pack('<HHIII', 0x0100, 0x10, 0x18, 1, NONE) + struct.pack('<II', si['android'], si[ANDROID_NS])
    def elem(e):
        nonlocal out
        tag, attrs, kids = e
        enc = []
        for ns, name, typ, val in sorted(attrs, key=lambda a: ATTR.get(a[1], 0) if a[0] else 0):
            nsi = si[ANDROID_NS] if ns else NONE
            if typ == 'str': raw, dt, data = si[val], 0x03, si[val]
            elif typ == 'int': raw, dt, data = NONE, 0x10, val
            elif typ == 'hex': raw, dt, data = NONE, 0x11, val
            elif typ == 'bool': raw, dt, data = NONE, 0x12, 0xffffffff if val else 0
            elif typ == 'ref': raw, dt, data = NONE, 0x01, val
            enc.append(struct.pack('<IIIHBBI', nsi, si[name], raw, 8, 0, dt, data))
        body = struct.pack('<IIHHHHHH', NONE, si[tag], 0x14, 0x14, len(enc), 0, 0, 0) + b''.join(enc)
        out += struct.pack('<HHIII', 0x0102, 0x10, 0x10 + len(body), 1, NONE) + body
        for k in kids: elem(k)
        out += struct.pack('<HHIII', 0x0103, 0x10, 0x18, 1, NONE) + struct.pack('<II', NONE, si[tag])
    elem(root)
    out += struct.pack('<HHIII', 0x0101, 0x10, 0x18, 1, NONE) + struct.pack('<II', si['android'], si[ANDROID_NS])
    return struct.pack('<HHI', 0x0003, 8, 8 + len(out)) + bytes(out)

A = lambda n, t, v: (True, n, t, v)
manifest = ('manifest', [(False, 'package', 'str', PKG), A('versionCode', 'int', CFG['versionCode']), A('versionName', 'str', CFG['versionName'])], [
    ('uses-sdk', [A('minSdkVersion', 'int', 26), A('targetSdkVersion', 'int', 36)], []),
    ('uses-permission', [A('name', 'str', 'android.permission.RECEIVE_BOOT_COMPLETED')], []),
    ('uses-permission', [A('name', 'str', 'android.permission.POST_NOTIFICATIONS')], []),
    ('uses-permission', [A('name', 'str', 'android.permission.ACCESS_NETWORK_STATE')], []),
    ('uses-permission', [A('name', 'str', 'android.permission.VIBRATE')], []),
    ('application', [A('label', 'str', CFG['label']), A('icon', 'ref', 0x7f010000), A('allowBackup', 'bool', True)], [
        ('activity', [A('name', 'str', PKG + '.Main'), A('exported', 'bool', True), A('configChanges', 'hex', 0xfa0), A('windowSoftInputMode', 'hex', 0x10)], [
            ('intent-filter', [], [
                ('action', [A('name', 'str', 'android.intent.action.MAIN')], []),
                ('category', [A('name', 'str', 'android.intent.category.LAUNCHER')], [])])]),
        ('receiver', [A('name', 'str', PKG + '.Alarm'), A('exported', 'bool', True)], [
            ('intent-filter', [], [('action', [A('name', 'str', 'android.intent.action.BOOT_COMPLETED')], [])])]),
    ]),
])

# ---------------- resources.arsc (one drawable: icon) ----------------
def arsc():
    gpool = strpool(['res/drawable/icon.png'])
    tpool, kpool = strpool(['drawable']), strpool(['icon'])
    spec = struct.pack('<HHIBBHI', 0x0202, 16, 20, 1, 0, 0, 1) + struct.pack('<I', 0)
    cfg = bytearray(64); struct.pack_into('<I', cfg, 0, 64); struct.pack_into('<H', cfg, 14, 0xffff)  # nodpi
    hsz = 20 + 64
    entries = struct.pack('<HHI', 8, 0, 0) + struct.pack('<HBBI', 8, 0, 0x03, 0)
    typ_body = struct.pack('<I', 0) + entries
    typ = struct.pack('<HHIBBHII', 0x0201, hsz, hsz + len(typ_body), 1, 0, 0, 1, hsz + 4) + bytes(cfg) + typ_body
    name = PKG.encode('utf-16-le').ljust(256, b'\0')
    phdr = 288
    pbody = tpool + kpool + spec + typ
    pkg = struct.pack('<HHII', 0x0200, phdr, phdr + len(pbody), 0x7f) + name + struct.pack('<IIIII', phdr, 1, phdr + len(tpool), 1, 0) + pbody
    body = gpool + pkg
    return struct.pack('<HHII', 0x0002, 12, 12 + len(body), 1) + body

if __name__ == '__main__':
    out = sys.argv[1]; assets = sys.argv[2]; icon = sys.argv[3]
    dex, tables = build([main, bridge, alarm, ui, aw, pr, bk])
    open('/tmp/classes.dex', 'wb').write(dex)
    open('/tmp/AndroidManifest.xml', 'wb').write(axml(manifest))
    open('/tmp/resources.arsc', 'wb').write(arsc())
    unsigned = out + '.unsigned'
    with zipfile.ZipFile(unsigned, 'w') as z:
        z.write('/tmp/AndroidManifest.xml', 'AndroidManifest.xml', zipfile.ZIP_DEFLATED)
        z.write('/tmp/classes.dex', 'classes.dex', zipfile.ZIP_DEFLATED)
        z.write('/tmp/resources.arsc', 'resources.arsc', zipfile.ZIP_STORED)
        z.write(icon, 'res/drawable/icon.png', zipfile.ZIP_STORED)
        for dp, dn, fn in sorted(os.walk(assets)):
            dn.sort()
            for f in sorted(fn):
                full = os.path.join(dp, f); rel = os.path.relpath(full, assets).replace(os.sep, '/')
                z.write(full, 'assets/' + rel, zipfile.ZIP_STORED if f.endswith(('.mp3', '.woff2')) else zipfile.ZIP_DEFLATED)
    print('dex', len(dex), 'bytes;', len(tables['methods']), 'method refs')
