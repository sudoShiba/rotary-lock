/*
  RotaryLock - ESP32 + A4988 + NEMA 17, controlled over BLE
  https://blog.robertozunica.dev

  Pins (see hardware/WIRING.md):
    GPIO 25 -> A4988 DIR
    GPIO 26 -> A4988 STEP
    GPIO 27 -> A4988 EN   (active LOW, 10k pull-up to 3V3 keeps the driver off at boot)
    GPIO 33 <- push button to GND (toggle lock/unlock by hand)
    GPIO 32 <- end stop to GND   (reserved, read but not used yet)
    GPIO 2  -> on-board LED      (on while the motor moves)

  BLE:
    Command characteristic (write, pairing required):
      "1" or 0x01 -> unlock (turn right)
      "0" or 0x00 -> lock   (turn left)
    State characteristic (read + notify, pairing required):
      "locked" or "unlocked"

  The lock has no position sensor yet, so the firmware remembers the last
  state in flash and ignores a command that matches the current state.
*/

#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include <BLESecurity.h>
#include <Preferences.h>
#include "secrets.h"   // defines PIN_CODE (not committed, see secrets.example.h)

// ---------- Pins ----------
const int DIR_PIN = 25;
const int STEP_PIN = 26;
const int ENABLE_PIN = 27;
const int BUTTON_PIN = 33;
const int ENDSTOP_PIN = 32;
const int LED_PIN = 2;

// ---------- Motion settings ----------
const int STEPS = 200;            // 200 steps = 1 full turn (full step mode)
const int STEP_DELAY_US = 2000;   // higher = slower but more torque
const bool UNLOCK_DIR = HIGH;     // flip to LOW if unlock turns the wrong way

// ---------- BLE ----------
#define SERVICE_UUID "8f1c0001-4b6e-4f2a-9c3d-7a1e5b2c9d10"
#define COMMAND_UUID "8f1c0002-4b6e-4f2a-9c3d-7a1e5b2c9d10"
#define STATE_UUID   "8f1c0003-4b6e-4f2a-9c3d-7a1e5b2c9d10"

enum Command { NONE = -1, LOCK = 0, UNLOCK = 1 };
volatile int pendingCommand = NONE;

BLECharacteristic *stateCharacteristic = nullptr;
Preferences prefs;
bool isLocked = true;

// ---------- Helpers ----------
void publishState() {
  const char *text = isLocked ? "locked" : "unlocked";
  Serial.printf("State: %s\n", text);
  if (stateCharacteristic) {
    stateCharacteristic->setValue(text);
    stateCharacteristic->notify();
  }
}

void saveState() {
  prefs.putBool("locked", isLocked);
}

// Turn the motor a fixed number of steps. The driver is only enabled
// while moving: less heat and lower power draw when idle.
void rotate(bool direction) {
  digitalWrite(LED_PIN, HIGH);
  digitalWrite(ENABLE_PIN, LOW);
  delay(5);
  digitalWrite(DIR_PIN, direction);
  for (int i = 0; i < STEPS; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(STEP_DELAY_US);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(STEP_DELAY_US);
  }
  digitalWrite(ENABLE_PIN, HIGH);
  digitalWrite(LED_PIN, LOW);
}

void runCommand(int command) {
  if (command == UNLOCK && isLocked) {
    Serial.println("Unlocking");
    rotate(UNLOCK_DIR);
    isLocked = false;
  } else if (command == LOCK && !isLocked) {
    Serial.println("Locking");
    rotate(!UNLOCK_DIR);
    isLocked = true;
  } else {
    Serial.println("Already in that state, ignoring");
  }
  saveState();
  publishState();
}

// ---------- BLE callbacks ----------
// Only store the command here; the motor runs in loop()
// so the BLE stack is never blocked.
class CommandCallback : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *characteristic) {
    String value = characteristic->getValue().c_str();
    if (value.length() == 0) return;
    if (value[0] == '1' || value[0] == 1) pendingCommand = UNLOCK;
    if (value[0] == '0' || value[0] == 0) pendingCommand = LOCK;
  }
};

class ServerCallback : public BLEServerCallbacks {
  void onConnect(BLEServer *server) { Serial.println("Phone connected"); }
  void onDisconnect(BLEServer *server) {
    Serial.println("Phone disconnected");
    BLEDevice::startAdvertising();  // become visible again
  }
};

void setupBLE() {
  BLEDevice::init("RotaryLock");

  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallback());
  BLEService *service = server->createService(SERVICE_UUID);

  BLECharacteristic *command = service->createCharacteristic(
      COMMAND_UUID, BLECharacteristic::PROPERTY_WRITE);
  command->setCallbacks(new CommandCallback());
  command->setAccessPermissions(ESP_GATT_PERM_WRITE_ENC_MITM);

  stateCharacteristic = service->createCharacteristic(
      STATE_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  stateCharacteristic->setAccessPermissions(ESP_GATT_PERM_READ_ENC_MITM);
  stateCharacteristic->addDescriptor(new BLE2902());
  stateCharacteristic->setValue(isLocked ? "locked" : "unlocked");

  // Security: static PIN, bonding, MITM protection, secure connections.
  // On older ESP32 board packages (2.x), replace setPassKey + setAuthenticationMode
  // with: security->setStaticPIN(PIN_CODE);
  BLESecurity *security = new BLESecurity();
  security->setPassKey(true, PIN_CODE);
  security->setCapability(ESP_IO_CAP_OUT);
  security->setAuthenticationMode(true, true, true);

  service->start();

  BLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
}

// ---------- Manual button (debounced) ----------
void checkButton() {
  static bool lastReading = HIGH;
  static bool stableState = HIGH;
  static unsigned long lastChange = 0;

  bool reading = digitalRead(BUTTON_PIN);
  if (reading != lastReading) {
    lastChange = millis();
    lastReading = reading;
  }
  if (millis() - lastChange > 50 && reading != stableState) {
    stableState = reading;
    if (stableState == LOW) {   // pressed
      pendingCommand = isLocked ? UNLOCK : LOCK;
    }
  }
}

void setup() {
  Serial.begin(115200);

  pinMode(DIR_PIN, OUTPUT);
  pinMode(STEP_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, HIGH);   // driver off until we move
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(ENDSTOP_PIN, INPUT_PULLUP);

  prefs.begin("rotarylock", false);
  isLocked = prefs.getBool("locked", true);

  setupBLE();
  Serial.printf("Ready (%s), waiting for Bluetooth...\n", isLocked ? "locked" : "unlocked");
}

void loop() {
  checkButton();

  if (pendingCommand != NONE) {
    int command = pendingCommand;
    pendingCommand = NONE;
    runCommand(command);
  }

  delay(10);
}
