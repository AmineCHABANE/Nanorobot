// =====================================================================
//  Champ tournant 3 axes pour microrobot hélicoïdal (Hélice v1)
//  Carte : ESP32 DevKit (cœur Arduino-ESP32 2.x ou 3.x)
//  Puissance : 3 modules pont en H BTS7960 (IBT-2), un par paire de bobines
//
//  Commandes série (115200 bauds, une par ligne) :
//    ON                 active le champ tournant
//    OFF                coupe tout (robot arrêté)
//    F <Hz>             fréquence de rotation, 0.5 à 60 Hz
//    B <mT>             amplitude du champ, 0 à BMAX_mT
//    DIR <lacet> <tangage>  direction de nage en degrés
//    REV                inverse le sens de rotation (le robot recule)
//    HOLD               champ fixe : le robot s'aligne et s'immobilise
//    CAL <x> <y> <z>    mT obtenus à 100 % de rapport cyclique sur chaque axe
//    STATUS             affiche l'état
//  Sécurité : bouton d'arrêt d'urgence sur PIN_ARRET (vers GND),
//  coupure automatique après DUREE_MAX_MS sans commande.
// =====================================================================
#include <Arduino.h>
#include <math.h>

// Compatibilité cœur ESP32 2.x et 3.x
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  #define PWM_ATTACH(pin, canal, f, bits) ledcAttach(pin, f, bits)
  #define PWM_WRITE(pin, canal, d)        ledcWrite(pin, d)
#else
  #define PWM_ATTACH(pin, canal, f, bits) do { ledcSetup(canal, f, bits); ledcAttachPin(pin, canal); } while (0)
  #define PWM_WRITE(pin, canal, d)        ledcWrite(canal, d)
#endif

// ---- Brochage (modifiable) ------------------------------------------
struct Axe { uint8_t rpwm, lpwm; };
const Axe AXES[3] = { {25, 26}, {27, 14}, {12, 13} };  // X, Y, Z
const uint8_t PIN_EN     = 33;  // R_EN et L_EN des 3 modules reliés ensemble
const uint8_t PIN_ARRET  = 32;  // bouton d'arrêt d'urgence (INPUT_PULLUP)
const uint8_t PIN_LED    = 2;   // LED témoin : allumée = champ actif

// ---- Paramètres -----------------------------------------------------
const uint32_t PWM_FREQ   = 20000;   // 20 kHz : inaudible
const uint8_t  PWM_BITS   = 10;      // 0..1023
const float    BMAX_mT    = 12.0f;
const uint32_t DUREE_MAX_MS = 10UL * 60UL * 1000UL;  // 10 min
const uint32_t PERIODE_US = 500;     // mise à jour du champ à 2 kHz

// mT produits à 100 % de rapport cyclique, à mesurer au gaussmètre (CAL)
float calib_mT[3] = { 13.0f, 13.0f, 13.0f };

// ---- État -----------------------------------------------------------
enum Mode { ARRET, TOURNANT, FIXE };
Mode   mode = ARRET;
float  freqHz = 5.0f, amplitude_mT = 5.0f;
float  lacet = 0.0f, tangage = 0.0f;   // degrés
int    sens = 1;
double phase = 0.0;
uint32_t dernierUs = 0, derniereCommandeMs = 0;
float u[3], v[3], n[3];                // base orthonormée : n = axe de nage

void calculerBase() {
  float l = radians(lacet), t = radians(tangage);
  n[0] = cosf(t) * cosf(l); n[1] = cosf(t) * sinf(l); n[2] = sinf(t);
  // u perpendiculaire à n, dans le plan horizontal si possible
  float ref[3] = {0, 0, 1};
  if (fabsf(n[2]) > 0.95f) { ref[0] = 1; ref[2] = 0; }
  u[0] = ref[1]*n[2] - ref[2]*n[1]; u[1] = ref[2]*n[0] - ref[0]*n[2]; u[2] = ref[0]*n[1] - ref[1]*n[0];
  float m = sqrtf(u[0]*u[0] + u[1]*u[1] + u[2]*u[2]);
  for (int i = 0; i < 3; i++) u[i] /= m;
  v[0] = n[1]*u[2] - n[2]*u[1]; v[1] = n[2]*u[0] - n[0]*u[2]; v[2] = n[0]*u[1] - n[1]*u[0];
}

void appliquerAxe(int i, float b_mT) {
  float d = b_mT / calib_mT[i];
  d = constrain(d, -1.0f, 1.0f);
  uint32_t duty = (uint32_t)(fabsf(d) * ((1 << PWM_BITS) - 1));
  if (d >= 0) { PWM_WRITE(AXES[i].lpwm, 2*i+1, 0); PWM_WRITE(AXES[i].rpwm, 2*i, duty); }
  else        { PWM_WRITE(AXES[i].rpwm, 2*i, 0); PWM_WRITE(AXES[i].lpwm, 2*i+1, duty); }
}

void couper(const char *raison) {
  mode = ARRET;
  for (int i = 0; i < 3; i++) { PWM_WRITE(AXES[i].rpwm, 2*i, 0); PWM_WRITE(AXES[i].lpwm, 2*i+1, 0); }
  digitalWrite(PIN_EN, LOW);
  digitalWrite(PIN_LED, LOW);
  Serial.printf("OFF (%s)\n", raison);
}

void activer(Mode m) {
  mode = m;
  digitalWrite(PIN_EN, HIGH);
  digitalWrite(PIN_LED, HIGH);
}

void afficherEtat() {
  const char *noms[] = {"ARRET", "TOURNANT", "FIXE"};
  Serial.printf("mode=%s f=%.2fHz B=%.2fmT dir=(%.1f,%.1f) sens=%d cal=(%.2f,%.2f,%.2f)\n",
                noms[mode], freqHz, amplitude_mT, lacet, tangage, sens,
                calib_mT[0], calib_mT[1], calib_mT[2]);
}

void traiter(String l) {
  l.trim(); l.toUpperCase();
  if (l.length() == 0) return;
  derniereCommandeMs = millis();
  char cmd[8] = {0}; float a = 0, b = 0, c = 0;
  int k = sscanf(l.c_str(), "%7s %f %f %f", cmd, &a, &b, &c);
  String s(cmd);
  if (s == "ON")          { activer(TOURNANT); Serial.println("ON"); }
  else if (s == "OFF")    { couper("commande"); }
  else if (s == "HOLD")   { activer(FIXE); Serial.println("HOLD"); }
  else if (s == "REV")    { sens = -sens; Serial.printf("sens=%d\n", sens); }
  else if (s == "F" && k >= 2)   { freqHz = constrain(a, 0.5f, 60.0f); Serial.printf("f=%.2f\n", freqHz); }
  else if (s == "B" && k >= 2)   { amplitude_mT = constrain(a, 0.0f, BMAX_mT); Serial.printf("B=%.2f\n", amplitude_mT); }
  else if (s == "DIR" && k >= 3) { lacet = a; tangage = constrain(b, -90.0f, 90.0f); calculerBase(); Serial.println("DIR ok"); }
  else if (s == "CAL" && k >= 4) { calib_mT[0] = a; calib_mT[1] = b; calib_mT[2] = c; Serial.println("CAL ok"); }
  else if (s == "STATUS") { afficherEtat(); }
  else Serial.println("? commandes : ON OFF F B DIR REV HOLD CAL STATUS");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_EN, OUTPUT); digitalWrite(PIN_EN, LOW);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_ARRET, INPUT_PULLUP);
  for (int i = 0; i < 3; i++) {
    PWM_ATTACH(AXES[i].rpwm, 2*i, PWM_FREQ, PWM_BITS);
    PWM_ATTACH(AXES[i].lpwm, 2*i+1, PWM_FREQ, PWM_BITS);
  }
  calculerBase();
  couper("démarrage");
  Serial.println("Hélice v1 - champ tournant prêt. Tapez STATUS.");
}

void loop() {
  static String ligne;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { traiter(ligne); ligne = ""; }
    else if (ligne.length() < 64) ligne += ch;
  }
  if (mode != ARRET && digitalRead(PIN_ARRET) == LOW) couper("arrêt d'urgence");
  if (mode != ARRET && millis() - derniereCommandeMs > DUREE_MAX_MS) couper("délai dépassé");

  uint32_t now = micros();
  if (now - dernierUs < PERIODE_US) return;
  float dt = (now - dernierUs) * 1e-6f;
  dernierUs = now;
  if (mode == ARRET) return;

  float cu, sv;
  if (mode == TOURNANT) {
    phase += 2.0 * M_PI * freqHz * dt * sens;
    if (phase > 2 * M_PI) phase -= 2 * M_PI;
    if (phase < 0) phase += 2 * M_PI;
    cu = cos(phase); sv = sin(phase);
  } else {            // FIXE : champ constant selon u
    cu = 1.0f; sv = 0.0f;
  }
  for (int i = 0; i < 3; i++) appliquerAxe(i, amplitude_mT * (cu * u[i] + sv * v[i]));
}
