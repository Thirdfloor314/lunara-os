/*
    Lunara OS login (SDDM, Qt 6). Plain QtQuick only, so it looks the same under any Controls style.
    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick 2.15

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0E1118"

    readonly property color cHighland: "#E4E2DC"
    readonly property color cRegolith: "#9297A3"
    readonly property color cMare: "#1B1F2A"
    readonly property color cRidge: "#343B4C"
    readonly property color cGold: "#E6C06E"
    readonly property color cGoldDim: "#B8954A"
    readonly property color cFlare: "#EB8471"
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
                        c.strokeStyle = "#1B1F2A"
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
