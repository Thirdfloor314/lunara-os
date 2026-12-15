"""Lunara logo + icon themes, wallpaper metadata, global themes (with the moon-phase
splash) and the SDDM login theme."""
import json
import math
import os
import shutil

import numpy as np
from PIL import Image

from tokens import NIGHT, DAY

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "build")
ART = os.path.join(BUILD, "_art")
N = NIGHT


# ------------------------------------------------------------------------- logo
def crescent_path(ca, ra, cb, rb):
    (ax, ay), (bx, by) = ca, cb
    d = math.hypot(bx - ax, by - ay)
    a = (ra * ra - rb * rb + d * d) / (2 * d)
    h = math.sqrt(ra * ra - a * a)
    px, py = ax + a * (bx - ax) / d, ay + a * (by - ay) / d
    ux, uy = -(by - ay) / d, (bx - ax) / d
    p1 = (px + h * ux, py + h * uy)
    p2 = (px - h * ux, py - h * uy)
    f = lambda p: f"{p[0]:.3f},{p[1]:.3f}"
    return f"M {f(p1)} A {ra},{ra} 0 1 1 {f(p2)} A {rb},{rb} 0 0 0 {f(p1)} Z"


def star_path(x, y, s, w=0.22):
    k = s * w
    return (f"M {x},{y - s} C {x + k * .4},{y - k} {x + k},{y - k * .4} {x + s},{y} "
            f"C {x + k},{y + k * .4} {x + k * .4},{y + k} {x},{y + s} "
            f"C {x - k * .4},{y + k} {x - k},{y + k * .4} {x - s},{y} "
            f"C {x - k},{y - k * .4} {x - k * .4},{y - k} {x},{y - s} Z")


CRESCENT = crescent_path((24, 24), 19, (31.5, 17.5), 15.5)
STAR = star_path(34.2, 15.0, 4.6)


def logo_svg(color=N["harvest"], star=N["highland"], symbolic=False):
    if symbolic:
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="16" height="16">'
                '<style id="current-color-scheme">.ColorScheme-Text{color:#232629;}</style>'
                f'<path d="{CRESCENT}" class="ColorScheme-Text" style="fill:currentColor"/>'
                f'<path d="{STAR}" class="ColorScheme-Text" style="fill:currentColor"/></svg>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">'
            f'<path d="{CRESCENT}" style="fill:{color}"/><path d="{STAR}" style="fill:{star}"/></svg>')


LOGO_NAMES = ["start-here", "start-here-kde", "start-here-kde-plasma", "distributor-logo", "fedora-logo-icon",
              "org.kde.plasma.kickoff"]


def icon_themes():
    for name, label, inherits, star in [("lunara", "Lunara", "breeze-dark,breeze,hicolor", N["highland"]),
                                        ("lunara-light", "Lunara Light", "breeze,hicolor", "#5B6170")]:
        d = os.path.join(BUILD, "icons", name)
        if os.path.exists(d):
            shutil.rmtree(d)
        for sub in ["scalable/apps", "scalable/places", "symbolic/apps", "symbolic/places"]:
            os.makedirs(os.path.join(d, sub))
        for n in LOGO_NAMES:
            for sub in ["scalable/apps", "scalable/places"]:
                open(os.path.join(d, sub, f"{n}.svg"), "w").write(logo_svg(star=star))
            for sub in ["symbolic/apps", "symbolic/places"]:
                open(os.path.join(d, sub, f"{n}-symbolic.svg"), "w").write(logo_svg(symbolic=True))
        open(os.path.join(d, "index.theme"), "w").write(
            f"[Icon Theme]\nName={label}\nComment=Breeze icons with the Lunara OS mark; folders follow the gold accent\n"
            f"Inherits={inherits}\nExample=folder\nFollowsColorScheme=true\nDisplayDepth=32\n"
            "Directories=scalable/apps,scalable/places,symbolic/apps,symbolic/places\n\n"
            "[scalable/apps]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Applications\n\n"
            "[scalable/places]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n\n"
            "[symbolic/apps]\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Applications\n\n"
            "[symbolic/places]\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n")
    os.makedirs(ART, exist_ok=True)
    open(os.path.join(ART, "lunara-logo.svg"), "w").write(logo_svg())
    print("icons ok")


# ------------------------------------------------------------------- wallpaper
def wallpaper_meta():
    d = os.path.join(BUILD, "wallpapers", "Lunara")
    json.dump({"KPlugin": {"Authors": [{"Name": "Lunara OS"}], "Id": "Lunara", "License": "CC-BY-SA-4.0",
                           "Name": "Lunara"}}, open(os.path.join(d, "metadata.json"), "w"), indent=4)


# ---------------------------------------------------------------------- splash
SPLASH_QML = r"""/*
    Lunara OS splash: the moon waxes from new to full as Plasma starts.
    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick

Rectangle {
    id: root
    color: "%(void)s"
    property int stage
    readonly property int phase: Math.max(0, Math.min(6, stage))
    readonly property int phaseMs: %(phase_ms)d

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#090C13" }
            GradientStop { position: 1.0; color: "#161A25" }
        }
    }

    Image {
        id: glow
        source: "images/glow.png"
        width: moon.width * 3.2
        height: width
        anchors.centerIn: moon
        smooth: true
        opacity: 0.10 + 0.90 * root.phase / 6
        Behavior on opacity { NumberAnimation { duration: root.phaseMs; easing.type: Easing.InOutQuad } }
    }

    Item {
        id: moon
        width: Math.round(Math.min(root.width, root.height) * 0.24)
        height: width
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -Math.round(height * 0.22)

        Repeater {
            model: 7
            Image {
                anchors.fill: parent
                source: "images/phase-" + index + ".png"
                sourceSize.width: 512
                sourceSize.height: 512
                smooth: true
                mipmap: true
                opacity: index === root.phase ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: root.phaseMs; easing.type: Easing.InOutQuad } }
            }
        }
    }

    Text {
        id: word
        text: "lunara"
        color: "%(highland)s"
        font.family: "URW Gothic"
        font.pixelSize: Math.round(moon.width * 0.21)
        font.letterSpacing: Math.round(font.pixelSize * 0.34)
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.horizontalCenterOffset: Math.round(font.letterSpacing / 2)
        anchors.top: moon.bottom
        anchors.topMargin: Math.round(moon.width * 0.34)
        opacity: root.stage >= 1 ? 0.9 : 0
        Behavior on opacity { NumberAnimation { duration: 900; easing.type: Easing.OutQuad } }
    }
}
"""


def glow_png(path, color=N["harvest"]):
    s = 512
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / (s / 2)
    a = np.clip(np.exp(-((d - 0.30) / 0.22).clip(0, None) ** 1.25 * 2.2) * (d < 1), 0, 1) * 0.55
    a *= np.clip((1 - d) / 0.15, 0, 1)
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    img = np.zeros((s, s, 4), np.uint8)
    img[..., :3] = c
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(path)


def lnf(ident, name, desc, scheme, icons, deco):
    d = os.path.join(BUILD, "plasma", "look-and-feel", ident)
    if os.path.exists(d):
        shutil.rmtree(d)
    c = os.path.join(d, "contents")
    os.makedirs(os.path.join(c, "splash", "images"))
    os.makedirs(os.path.join(c, "previews"))
    json.dump({"KPackageStructure": "Plasma/LookAndFeel",
               "KPlugin": {"Authors": [{"Name": "Lunara OS"}], "Category": "", "Description": desc,
                           "Id": ident, "License": "GPL-2.0-or-later", "Name": name, "Version": "1.0",
                           "Website": ""}},
              open(os.path.join(d, "metadata.json"), "w"), indent=4)
    open(os.path.join(c, "defaults"), "w").write(f"""[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme={scheme}

[kdeglobals][Icons]
Theme={icons}

[plasmarc][Theme]
name=lunara

[Wallpaper]
Image=Lunara

[kcminputrc][Mouse]
cursorTheme=Lunara-cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{deco}

[ksplashrc][KSplash]
Theme={ident}
""")
    open(os.path.join(c, "splash", "Splash.qml"), "w").write(
        SPLASH_QML % dict(void="#090C13", highland=N["highland"], phase_ms=650))
    for i in range(7):
        shutil.copy(os.path.join(ART, f"phase-{i}.png"), os.path.join(c, "splash", "images", f"phase-{i}.png"))
    glow_png(os.path.join(c, "splash", "images", "glow.png"))
    # placeholder previews (replaced by real screenshots after the shoot)
    scene = "night" if "Night" in name else "day"
    shot = os.path.join(HERE, "..", "screenshots", f"{scene}-2-windows.png")
    wp = shot if os.path.exists(shot) else os.path.join(
        BUILD, "wallpapers", "Lunara", "contents", "images_dark" if scene == "night" else "images", "1920x1080.png")
    im = Image.open(wp).convert("RGB")
    im.resize((640, 360), Image.LANCZOS).save(os.path.join(c, "previews", "preview.png"))
    im.save(os.path.join(c, "previews", "fullscreenpreview.jpg"), quality=90)
    print("lnf", ident, "ok")


# ------------------------------------------------------------------------ SDDM
SDDM_QML = r"""/*
    Lunara OS login (SDDM, Qt 6). Plain QtQuick only, so it looks the same under any Controls style.
    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick 2.15

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "%(void)s"

    readonly property color cHighland: "%(highland)s"
    readonly property color cRegolith: "%(regolith)s"
    readonly property color cMare: "%(mare)s"
    readonly property color cRidge: "%(ridge)s"
    readonly property color cGold: "%(harvest)s"
    readonly property color cGoldDim: "%(harvest_dim)s"
    readonly property color cFlare: "%(flare)s"
    readonly property string display: "URW Gothic"
    readonly property string ui: "Noto Sans"

    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property string userName: userModel.lastUser
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string sessionName: ""
    property bool failed: false
    property bool sessionsOpen: false
    property date now: new Date()

    function doLogin() {
        root.failed = false
        sddm.login(root.userName, password.text, root.sessionIndex)
    }

    Timer { interval: 1000; running: true; repeat: true; onTriggered: root.now = new Date() }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.failed = true
            password.text = ""
            password.forceActiveFocus()
            shake.restart()
        }
    }

    Image {
        anchors.fill: parent
        source: config.background ? config.background : "background.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    // scrim so the form stays readable over any wallpaper
    Rectangle {
        anchors { top: parent.top; bottom: parent.bottom; left: parent.left }
        width: parent.width * 0.6
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "#C0090C13" }
            GradientStop { position: 1.0; color: "#00090C13" }
        }
    }

    Column {
        id: panel
        x: Math.round(root.width * 0.085)
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: -Math.round(root.height * 0.03)
        width: Math.round(Math.max(360, root.width * 0.21))
        spacing: 0

        Text {
            text: Qt.formatTime(root.now, "hh:mm")
            color: root.cHighland
            font.family: root.display
            font.pixelSize: Math.round(root.height * 0.105)
            font.letterSpacing: -2
            renderType: Text.QtRendering
        }
        Text {
            text: Qt.formatDate(root.now, "dddd, d MMMM")
            color: root.cRegolith
            font.family: root.ui
            font.pixelSize: Math.round(root.height * 0.018)
            leftPadding: 4
        }
        Item { width: 1; height: Math.round(root.height * 0.07) }

        Column {
            spacing: 6
            Repeater {
                model: userModel
                delegate: Item {
                    id: chip
                    width: panel.width
                    height: 60
                    property bool sel: index === root.userIndex
                    onSelChanged: if (sel) root.userName = model.name
                    Component.onCompleted: if (sel) root.userName = model.name
                    Rectangle {
                        id: avatar
                        width: 48; height: 48; radius: 24
                        anchors.verticalCenter: parent.verticalCenter
                        color: root.cMare
                        border.width: chip.sel ? 2 : 1
                        border.color: chip.sel ? root.cGold : root.cRidge
                        Text {
                            anchors.centerIn: parent
                            text: (model.realName || model.name).charAt(0).toUpperCase()
                            color: root.cHighland
                            font.family: root.display
                            font.pixelSize: 22
                        }
                    }
                    Text {
                        anchors { left: avatar.right; leftMargin: 16; verticalCenter: parent.verticalCenter }
                        text: model.realName || model.name
                        color: chip.sel ? root.cHighland : root.cRegolith
                        font.family: root.ui
                        font.pixelSize: 19
                    }
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: { root.userIndex = index; password.forceActiveFocus() }
                    }
                }
            }
        }

        Item { width: 1; height: 18 }

        Row {
            spacing: 12
            transform: Translate { id: shakeT }
            SequentialAnimation {
                id: shake
                NumberAnimation { target: shakeT; property: "x"; to: -10; duration: 50 }
                NumberAnimation { target: shakeT; property: "x"; to: 9; duration: 70 }
                NumberAnimation { target: shakeT; property: "x"; to: -5; duration: 60 }
                NumberAnimation { target: shakeT; property: "x"; to: 0; duration: 60 }
            }

            Rectangle {
                id: field
                width: panel.width - 58
                height: 46
                radius: 23
                color: "#CC1B1F2A"
                border.width: 1
                border.color: root.failed ? root.cFlare : (password.activeFocus ? root.cGold : "#707686")
                TextInput {
                    id: password
                    anchors.fill: parent
                    leftPadding: 22
                    rightPadding: 22
                    verticalAlignment: TextInput.AlignVCenter
                    echoMode: TextInput.Password
                    passwordCharacter: "●"
                    color: root.cHighland
                    selectionColor: root.cGold
                    selectedTextColor: root.cMare
                    font.family: root.ui
                    font.pixelSize: 16
                    font.letterSpacing: 2
                    clip: true
                    focus: true
                    Keys.onReturnPressed: root.doLogin()
                    Keys.onEnterPressed: root.doLogin()
                }
                Text {
                    anchors { left: parent.left; leftMargin: 22; verticalCenter: parent.verticalCenter }
                    text: "Password"
                    color: root.cRegolith
                    font.family: root.ui
                    font.pixelSize: 16
                    visible: password.text.length === 0
                }
            }

            // the login button is a full moon
            Rectangle {
                width: 46; height: 46; radius: 23
                color: go.pressed ? root.cGoldDim : (go.containsMouse ? Qt.lighter(root.cGold, 1.08) : root.cGold)
                Canvas {
                    anchors.fill: parent
                    onPaint: {
                        var c = getContext("2d")
                        c.reset()
                        c.strokeStyle = "%(mare)s"
                        c.lineWidth = 2.2
                        c.lineCap = "round"
                        c.lineJoin = "round"
                        c.beginPath()
                        c.moveTo(15, 23); c.lineTo(31, 23)
                        c.moveTo(25, 17); c.lineTo(31, 23); c.lineTo(25, 29)
                        c.stroke()
                    }
                }
                MouseArea {
                    id: go
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.doLogin()
                }
                Accessible.role: Accessible.Button
                Accessible.name: "Log in"
            }
        }

        Text {
            topPadding: 14
            leftPadding: 22
            text: root.failed ? "That password didn't work. Try again." : (keyboard.capsLock ? "Caps Lock is on" : " ")
            color: root.failed ? root.cFlare : root.cGold
            font.family: root.ui
            font.pixelSize: 14
        }
    }

    // ---- bottom bar
    Text {
        id: sessionButton
        anchors { left: panel.left; bottom: parent.bottom; bottomMargin: Math.round(root.height * 0.045) }
        text: root.sessionName + "  ▾"
        color: sessionMouse.containsMouse ? root.cHighland : root.cRegolith
        font.family: root.ui
        font.pixelSize: 15
        MouseArea {
            id: sessionMouse
            anchors.fill: parent
            anchors.margins: -8
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.sessionsOpen = !root.sessionsOpen
        }
    }

    Repeater {   // keeps sessionName in sync
        model: sessionModel
        delegate: Item {
            property bool sel: index === root.sessionIndex
            onSelChanged: if (sel) root.sessionName = model.name
            Component.onCompleted: if (sel) root.sessionName = model.name
        }
    }

    Rectangle {
        visible: root.sessionsOpen
        anchors { left: sessionButton.left; leftMargin: -14; bottom: sessionButton.top; bottomMargin: 14 }
        width: 280
        height: sessionList.height + 16
        radius: 12
        color: "#F21B1F2A"
        border.width: 1
        border.color: root.cRidge
        Column {
            id: sessionList
            y: 8
            width: parent.width
            Repeater {
                model: sessionModel
                delegate: Rectangle {
                    width: sessionList.width
                    height: 38
                    color: rowMouse.containsMouse ? "#262B38" : "transparent"
                    Text {
                        anchors { left: parent.left; leftMargin: 16; verticalCenter: parent.verticalCenter }
                        text: model.name
                        color: index === root.sessionIndex ? root.cGold : root.cHighland
                        font.family: root.ui
                        font.pixelSize: 15
                    }
                    MouseArea {
                        id: rowMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: { root.sessionIndex = index; root.sessionsOpen = false; password.forceActiveFocus() }
                    }
                }
            }
        }
    }

    Row {
        anchors { right: parent.right; rightMargin: Math.round(root.width * 0.04); bottom: parent.bottom
                  bottomMargin: Math.round(root.height * 0.045) }
        spacing: 32
        Repeater {
            model: [
                { label: "Sleep", act: "suspend", ok: sddm.canSuspend },
                { label: "Restart", act: "reboot", ok: sddm.canReboot },
                { label: "Shut down", act: "powerOff", ok: sddm.canPowerOff }
            ]
            delegate: Text {
                visible: modelData.ok
                text: modelData.label
                color: pm.containsMouse ? root.cHighland : root.cRegolith
                font.family: root.ui
                font.pixelSize: 15
                MouseArea {
                    id: pm
                    anchors.fill: parent
                    anchors.margins: -8
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        if (modelData.act === "suspend") sddm.suspend()
                        else if (modelData.act === "reboot") sddm.reboot()
                        else sddm.powerOff()
                    }
                }
            }
        }
    }

    Component.onCompleted: password.forceActiveFocus()
}
"""


def sddm():
    d = os.path.join(BUILD, "sddm", "lunara")
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    open(os.path.join(d, "Main.qml"), "w").write(SDDM_QML % dict(N))
    open(os.path.join(d, "theme.conf"), "w").write("[General]\nbackground=background.png\n")
    open(os.path.join(d, "metadata.desktop"), "w").write(
        "[SddmGreeterTheme]\nName=Lunara\nDescription=Lunara OS login: moonlit, left-aligned, full-moon login button\n"
        "Author=Lunara OS\nLicense=GPL-2.0-or-later\nType=sddm-theme\nVersion=1.0\nWebsite=\n"
        "Screenshot=preview.png\nMainScript=Main.qml\nConfigFile=theme.conf\nTheme-Id=lunara\n"
        "Theme-API=2.0\nQtVersion=6\n")
    shutil.copy(os.path.join(BUILD, "wallpapers", "Lunara", "contents", "images_dark", "2560x1440.png"),
                os.path.join(d, "background.png"))
    shot = os.path.join(HERE, "..", "screenshots", "sddm-login.png")
    Image.open(shot if os.path.exists(shot) else os.path.join(d, "background.png")).convert("RGB").resize(
        (640, 360), Image.LANCZOS).save(os.path.join(d, "preview.png"))
    print("sddm ok")


if __name__ == "__main__":
    icon_themes()
    wallpaper_meta()
    lnf("org.lunara.night.desktop", "Lunara Night",
        "Lunara OS: basalt night, harvest-gold accent, moon-phase window buttons", "LunaraNight", "lunara", "Lunara-Night")
    lnf("org.lunara.day.desktop", "Lunara Day",
        "Lunara OS: lunar-dust daylight with the daytime moon", "LunaraDay", "lunara-light", "Lunara-Day")
    sddm()
