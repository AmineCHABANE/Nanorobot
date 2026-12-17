// Lévitation acoustique à ondes stationnaires (Pack TP n° 3, TP 10) - ESP32 + L298N.
// Deux émetteurs 40 kHz (récupérés sur des modules HC-SR04) face à face, en parallèle
// sur la sortie OUT1/OUT2 du L298N. Les petites billes de polystyrène se piègent
// aux nœuds de pression, espacés d'une demi-longueur d'onde (≈ 4,3 mm à 40 kHz).
//
// Câblage : GPIO 25 -> IN1, GND -> IN2, ENA cavalier en place (ou 3,3 V),
// alimentation 9 à 12 V sur le L298N, masse commune avec l'ESP32.
// Commandes série (115200 bauds, fin de ligne \n) :
//   ON | OFF | F <hertz entre 38000 et 42000> | STATUS
// Sûreté : arrêt automatique après 10 min d'émission ; lignes de plus de 64 caractères
// ou fréquences hors plage refusées.
// Licence MIT, projet Nanorobot.

const int BROCHE = 25;
const uint32_t F_MIN = 38000, F_MAX = 42000;
const unsigned long DUREE_MAX_MS = 10UL * 60UL * 1000UL;
const int CANAL = 0, RESOLUTION = 8;

uint32_t frequence = 40000;
bool actif = false;
unsigned long debut = 0;
String ligne;

void emettre(bool on);
void statut();
void traiter(String c);

void emettre(bool on) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  if (on) { ledcAttach(BROCHE, frequence, RESOLUTION); ledcWrite(BROCHE, 128); }
  else { ledcDetach(BROCHE); pinMode(BROCHE, OUTPUT); digitalWrite(BROCHE, LOW); }
#else
  if (on) { ledcSetup(CANAL, frequence, RESOLUTION); ledcAttachPin(BROCHE, CANAL); ledcWrite(CANAL, 128); }
  else { ledcDetachPin(BROCHE); pinMode(BROCHE, OUTPUT); digitalWrite(BROCHE, LOW); }
#endif
  actif = on;
  if (on) debut = millis();
}

void statut() {
  Serial.printf("STATUS %s F=%lu Hz demi-longueur=%.2f mm\n", actif ? "ON" : "OFF",
                (unsigned long)frequence, 343000.0 / (2.0 * frequence));
}

void traiter(String c) {
  c.trim();
  c.toUpperCase();
  if (c == "ON") { emettre(true); statut(); }
  else if (c == "OFF") { emettre(false); statut(); }
  else if (c == "STATUS") statut();
  else if (c.startsWith("F ")) {
    long f = c.substring(2).toInt();
    if (f < (long)F_MIN || f > (long)F_MAX) { Serial.println("ERR frequence hors plage 38000-42000"); return; }
    frequence = (uint32_t)f;
    if (actif) emettre(true);
    statut();
  } else Serial.println("ERR commandes : ON, OFF, F <Hz>, STATUS");
}

void setup() {
  Serial.begin(115200);
  pinMode(BROCHE, OUTPUT);
  digitalWrite(BROCHE, LOW);
  Serial.println("Levitation acoustique prete. Tapez ON.");
}

void loop() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { if (ligne.length()) traiter(ligne); ligne = ""; }
    else if (ligne.length() < 64) ligne += ch;
    else { ligne = ""; Serial.println("ERR ligne trop longue"); }
  }
  if (actif && millis() - debut > DUREE_MAX_MS) { emettre(false); Serial.println("ARRET securite : 10 min atteintes"); }
}
