#include <Preferences.h>

Preferences prefs;
const int GREEN = 25, RED = 26, YELLOW = 27;
String wl;  // whitelist stored as |serial1|serial2|

void leds(int g, int r, int y) {
  digitalWrite(GREEN, g);
  digitalWrite(RED, r);
  digitalWrite(YELLOW, y);
}

void setup() {
  Serial.begin(115200);
  pinMode(GREEN, OUTPUT);
  pinMode(RED, OUTPUT);
  pinMode(YELLOW, OUTPUT);
  leds(0, 0, 0);
  prefs.begin("usb", false);
  wl = prefs.getString("list", "|");
}

void loop() {
  if (!Serial.available()) return;
  String m = Serial.readStringUntil('\n');
  m.trim();

  if (m == "PING") {
    Serial.println("PONG");
  }
  else if (m.startsWith("CHECK,")) {
    String s = m.substring(6);
    leds(0, 0, 1);              // yellow = checking
    delay(500);
    if (wl.indexOf("|" + s + "|") >= 0) {
      leds(1, 0, 0);            // green = allowed
      Serial.println("ALLOW");
    } else {
      leds(0, 1, 0);            // red = rejected
      Serial.println("DENY");
    }
  }
  else if (m.startsWith("ADD,")) {
    String s = m.substring(4);
    if (wl.indexOf("|" + s + "|") < 0) {
      wl += s + "|";
      prefs.putString("list", wl);
    }
    Serial.println("OK");
  }
  else if (m == "CLEAR") {
    wl = "|";
    prefs.putString("list", wl);
    Serial.println("OK");
  }
}