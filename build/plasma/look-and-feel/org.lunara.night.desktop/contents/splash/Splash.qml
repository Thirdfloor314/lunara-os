/*
    Lunara OS splash: the moon waxes from new to full as Plasma starts.
    SPDX-License-Identifier: GPL-2.0-or-later
*/
import QtQuick

Rectangle {
    id: root
    color: "#090C13"
    property int stage
    readonly property int phase: Math.max(0, Math.min(6, stage))
    readonly property int phaseMs: 650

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
        color: "#E4E2DC"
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
