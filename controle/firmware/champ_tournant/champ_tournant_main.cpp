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
//    SENS <1|-1>        fixe le sens absolu (utile au pilote automatique ; -1 si l'hélice est gauche)
//    HOLD               champ fixe : le robot s'aligne et s'immobilise
//    CAL <x> <y> <z>    mT obtenus à 100 % de rapport cyclique sur chaque axe
//    STATUS             affiche l'état
//    SEQ ADD <lacet> <tangage> <Hz> <mT> <ms>   ajoute une étape (Hz négatif = sens inverse)
//    SEQ GRAD <X+|X-|Y+|Y-> <%> <mT> <ms>    étape gradient (kit gradient) : traction, champ d'orientation mT
//    SEQ PAUSE <ms>                             étape sans champ (roue libre d'un patineur, attente)
//    SEQ RUN | SEQ LIST | SEQ CLEAR             exécute, liste, efface la séquence (32 étapes max)
//    CALAUTO <0|1|2>    calibre l'axe X, Y ou Z avec un capteur Hall SS49E (sur PIN_HALL),
//                       orienté selon cet axe, au centre des bobines
//    CHAMP | CHAMP ZERO | CHAMP REF   surveillance continue (SURVEILLANCE_CHAMP=1) : 3 capteurs Hall
//                       sur un ADS1115 (I2C, GPIO 21/22). ZERO : décalages à champ coupé ; REF : le
//                       rapport mesure / consigne actuel devient la référence. Si un axe s'écarte de plus
//                       de 30 % de sa référence pendant 3 s, le champ est coupé (bobine ou pont défaillant).
//    GRAD <X+|X-|Y+|Y-> <%>  mode gradient (kit gradient, KIT_GRADIENT=1) : tire le robot
//                       en ligne droite. Les deux bobines de l'axe sont commandées séparément :
//                       courants opposés = gradient (paire anti-Helmholtz), partie commune =
//                       champ d'orientation (B, réduit si besoin pour qu'aucune bobine ne dépasse 100 %).
//  Sécurité : bouton d'arrêt d'urgence sur PIN_ARRET (vers GND) ET, en série,
//  coupure matérielle de la ligne EN (voir nomenclature.md) ; résistance de
//  rappel 10 kΩ de EN vers GND ; coupure automatique après DUREE_MAX_MS sans
//  commande (STATUS ne compte pas) ; budget thermique des bobines ; chien de
//  garde matériel (redémarrage, donc champ coupé, si la boucle se bloque) ;
//  toute valeur non finie (nan, inf) ou ligne trop longue est refusée.
// =====================================================================
#include <Arduino.h>
#include <math.h>
#ifndef SURVEILLANCE_CHAMP
#define SURVEILLANCE_CHAMP 0
#endif
#if SURVEILLANCE_CHAMP
  #include <Wire.h>
#endif
#if defined(ARDUINO_ARCH_ESP32)
  #include <esp_task_wdt.h>
#endif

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
// GPIO 12 est une broche de démarrage (strapping) : on ne l'utilise pas.
const Axe AXES[3] = { {25, 26}, {27, 14}, {18, 19} };  // X, Y, Z
// Kit gradient (facultatif) : la deuxième bobine des paires X et Y reçoit son propre
// BTS7960 au lieu d'être en série avec la première. Sans le kit, laisser KIT_GRADIENT à 0.
#ifndef KIT_GRADIENT
#define KIT_GRADIENT 0
#endif
const Axe AXES2[2] = { {16, 17}, {23, 13} };              // 2e bobine de X et de Y
// Gradient produit à 100 % en anti-Helmholtz, rapporté au champ à 100 % en Helmholtz (T/m par T),
// pour des bobines écartées de leur rayon : 40 pour X (rayon 30 mm), 31,6 pour Y (rayon 38 mm).
// Recalculer avec scripts/gradient.py si les bobines changent.
const float    GRAD_PAR_CHAMP[2] = { 40.0f, 31.6f };
const uint8_t PIN_EN     = 33;  // R_EN et L_EN des 3 modules reliés ensemble
const uint8_t PIN_ARRET  = 32;  // bouton d'arrêt d'urgence (INPUT_PULLUP)
const uint8_t PIN_LED    = 2;   // LED témoin : allumée = champ actif
const uint8_t PIN_HALL   = 34;  // sortie du capteur Hall SS49E (entrée ADC1)
const float   HALL_mV_PAR_mT = 18.0f;   // SS49E : environ 1,8 mV/G, à vérifier sur la fiche du capteur

// ---- Paramètres -----------------------------------------------------
const uint32_t PWM_FREQ   = 20000;   // 20 kHz : inaudible
const uint8_t  PWM_BITS   = 10;      // 0..1023
const float    BMAX_mT    = 12.0f;
const uint32_t DUREE_MAX_MS = 10UL * 60UL * 1000UL;  // 10 min
const uint32_t PERIODE_US = 500;     // mise à jour du champ à 2 kHz
const float    CAL_MIN_mT = 1.0f, CAL_MAX_mT = 50.0f;   // calibration plausible
const unsigned LIGNE_MAX  = 64;      // caractères par commande
// Budget thermique (par bobine, v0.9) : pour chaque bobine, intégrale à fuite du carré du
// rapport cyclique (la chaleur dégagée est en R·I², I proportionnel au rapport cyclique),
// constante TAU_S. Une bobine à 100 % en continu est coupée après TAU_S·ln(5) ≈ 8 min ;
// ON refusé tant que la bobine la plus chaude n'est pas redescendue sous CHARGE_REPRISE.
// Tient compte de la calibration (une bobine faible travaille plus près de 100 %) et du
// mode : en champ tournant chaque bobine ne chauffe qu'à moitié, en HOLD une seule chauffe,
// en GRAD la bobine qui porte commun + gradient chauffe le plus.
const float    TAU_S = 300.0f, CHARGE_COUPURE = 240.0f, CHARGE_REPRISE = 120.0f;
const uint32_t WDT_S = 3;            // chien de garde matériel

// mT produits à 100 % de rapport cyclique, à mesurer au gaussmètre (CAL)
float calib_mT[3] = { 13.0f, 13.0f, 13.0f };

// ---- État -----------------------------------------------------------
enum Mode { ARRET, TOURNANT, FIXE, GRADIENT };
Mode   mode = ARRET;
float  freqHz = 5.0f, amplitude_mT = 5.0f;
float  lacet = 0.0f, tangage = 0.0f;   // degrés
int    sens = 1;
double phase = 0.0;
uint32_t dernierUs = 0, derniereCommandeMs = 0;
float  charge_s = 0.0f;                // budget thermique de la bobine la plus chaude (s équivalentes à 100 %)
const int NB_BOBINES = 5;              // X, Y, Z, puis 2e bobine de X et de Y (kit gradient)
float  charge_axe[NB_BOBINES] = {0, 0, 0, 0, 0};
float  dutyCarre[NB_BOBINES] = {0, 0, 0, 0, 0};   // carré du rapport cyclique de chaque bobine
int    gradAxe = 0, gradSigne = 1;     // mode GRADIENT : axe (0 = X, 1 = Y) et sens de traction
float  gradFrac = 0.0f;                // part de gradient (0 à 1 du rapport cyclique)
float  consigne_mT[3] = {0, 0, 0};     // champ demandé à chaque axe (1re bobine), pour la surveillance
float u[3], v[3], n[3];                // base orthonormée : n = axe de nage

// ---- Séquences (trajectoires programmées, essaims) -------------------
// grad : 0 = champ tournant ; 1, 2, 3, 4 = gradient X+, X-, Y+, Y- (f porte alors le pourcentage).
struct Etape { float lacet, tangage, f, b; int8_t sens; uint32_t duree_ms; int8_t grad; };
const int SEQ_MAX = 32;
Etape seq[SEQ_MAX];
int nSeq = 0, etapeCourante = -1;
uint32_t debutEtapeMs = 0;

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

void ecrireBobine(const Axe &a, int canal, int bobine, float d) {   // d : rapport cyclique signé, -1 à 1
  d = constrain(d, -1.0f, 1.0f);
  dutyCarre[bobine] = d * d;
  uint32_t duty = (uint32_t)(fabsf(d) * ((1 << PWM_BITS) - 1));
  if (d >= 0) { PWM_WRITE(a.lpwm, canal + 1, 0); PWM_WRITE(a.rpwm, canal, duty); }
  else        { PWM_WRITE(a.rpwm, canal, 0); PWM_WRITE(a.lpwm, canal + 1, duty); }
}

void appliquerAxe(int i, float b_mT) {
  consigne_mT[i] = b_mT;
  float d = b_mT / calib_mT[i];
  ecrireBobine(AXES[i], 2*i, i, d);
#if KIT_GRADIENT
  if (i < 2) ecrireBobine(AXES2[i], 6 + 2*i, 3 + i, d);       // hors mode gradient : les deux bobines ensemble
#endif
}

// Mode gradient : bobine 1 = commun + gradient, bobine 2 = commun - gradient.
void appliquerGradient() {
#if KIT_GRADIENT
  int i = gradAxe;
  float commun = fminf(amplitude_mT / calib_mT[i], 1.0f - gradFrac);
  float g = gradSigne * gradFrac;
  for (int k = 0; k < 3; k++) if (k != i) appliquerAxe(k, 0.0f);
  consigne_mT[i] = (commun + g) * calib_mT[i];
  for (int k = 0; k < 3; k++) if (k != i) consigne_mT[k] = 0;
  ecrireBobine(AXES[i], 2*i, i, commun + g);
  ecrireBobine(AXES2[i], 6 + 2*i, 3 + i, commun - g);
#endif
}

void couper(const char *raison) {
  mode = ARRET;
  etapeCourante = -1;
  for (int i = 0; i < 3; i++) { PWM_WRITE(AXES[i].rpwm, 2*i, 0); PWM_WRITE(AXES[i].lpwm, 2*i+1, 0); }
  for (int i = 0; i < NB_BOBINES; i++) dutyCarre[i] = 0;
  for (int i = 0; i < 3; i++) consigne_mT[i] = 0;
#if KIT_GRADIENT
  for (int i = 0; i < 2; i++) { PWM_WRITE(AXES2[i].rpwm, 6 + 2*i, 0); PWM_WRITE(AXES2[i].lpwm, 7 + 2*i, 0); }
#endif
  digitalWrite(PIN_EN, LOW);
  digitalWrite(PIN_LED, LOW);
  Serial.printf("OFF (%s)\n", raison);
}

bool activer(Mode m) {
  if (charge_s > CHARGE_REPRISE) {
    Serial.printf("refuse : bobines chaudes (charge %.0f s), attendre\n", charge_s);
    return false;
  }
  mode = m;
  digitalWrite(PIN_EN, HIGH);
  digitalWrite(PIN_LED, HIGH);
  return true;
}

void afficherEtat() {
  const char *noms[] = {"ARRET", "TOURNANT", "FIXE", "GRADIENT"};
  Serial.printf("mode=%s f=%.2fHz B=%.2fmT dir=(%.1f,%.1f) sens=%d cal=(%.2f,%.2f,%.2f) charge=%.0fs\n",
                noms[mode], freqHz, amplitude_mT, lacet, tangage, sens,
                calib_mT[0], calib_mT[1], calib_mT[2], charge_s);
  if (mode == GRADIENT)
    Serial.printf("gradient axe=%c%c %g%% soit %.2f T/m\n", gradAxe ? 'Y' : 'X', gradSigne > 0 ? '+' : '-',
                  gradFrac * 100, GRAD_PAR_CHAMP[gradAxe] * calib_mT[gradAxe] * 1e-3f * gradFrac);
}

void lancerEtape(int k) {
  etapeCourante = k;
  debutEtapeMs = millis();
  amplitude_mT = seq[k].b;
  bool ok;
  if (seq[k].grad) {
    gradAxe = (seq[k].grad - 1) / 2; gradSigne = (seq[k].grad % 2) ? 1 : -1; gradFrac = seq[k].f / 100.0f;
    ok = activer(GRADIENT);
  } else {
    lacet = seq[k].lacet; tangage = seq[k].tangage; calculerBase();
    freqHz = seq[k].f; sens = seq[k].sens;
    ok = activer(TOURNANT);
  }
  if (!ok) { couper("séquence refusée"); return; }
  Serial.printf("SEQ etape %d/%d\n", k + 1, nSeq);
}

// Ajoute une étape si la séquence a la place et le temps ; renvoie false (et l'a dit) sinon.
bool ajouterEtape(const Etape &et, float duree) {
  if (nSeq >= SEQ_MAX) { Serial.println("SEQ pleine"); return false; }
  uint32_t total = 0; for (int i = 0; i < nSeq; i++) total += seq[i].duree_ms;
  if (!(duree > 0) || total + (uint32_t)duree > DUREE_MAX_MS) { Serial.println("SEQ duree refusee"); return false; }
  seq[nSeq] = et; seq[nSeq].duree_ms = (uint32_t)duree; nSeq++;
  Serial.printf("SEQ %d etapes\n", nSeq);
  return true;
}

void traiterSeq(const char *reste) {
  char sous[8] = {0}; float a = 0, b = 0, c = 0, d = 0, e = 0;
  int k = sscanf(reste, "%7s %f %f %f %f %f", sous, &a, &b, &c, &d, &e);
  String s(sous);
  if (s == "GRAD") {
#if KIT_GRADIENT
    char ax[4] = {0}; float pct = NAN, bo = NAN, ms = NAN;
    int n = sscanf(reste, " %*7s %3s %f %f %f", ax, &pct, &bo, &ms);
    String x(ax);
    int8_t g = x == "X+" ? 1 : x == "X-" ? 2 : x == "Y+" ? 3 : x == "Y-" ? 4 : 0;
    if (n < 4 || !g || !isfinite(pct) || !isfinite(bo) || !isfinite(ms) || pct < 0.1f || pct > 100 || bo < 0) {
      Serial.println("SEQ GRAD refusee : SEQ GRAD X+|X-|Y+|Y- <0.1 a 100 %> <mT> <ms>"); return;
    }
    ajouterEtape({0, 0, pct, fminf(bo, BMAX_mT), 1, 0, g}, ms);
#else
    Serial.println("SEQ GRAD refusee : kit gradient absent (KIT_GRADIENT=0)");
#endif
  } else if (s == "PAUSE" && k >= 2) {
    if (!isfinite(a)) { Serial.println("SEQ valeur refusee"); return; }
    ajouterEtape({lacet, tangage, 1.0f, 0.0f, 1, 0, 0}, a);       // champ nul : le robot n'est plus commandé
  } else if (s == "ADD" && k >= 6) {
    if (!isfinite(a) || !isfinite(b) || !isfinite(c) || !isfinite(d) || !isfinite(e)) {
      Serial.println("SEQ valeur refusee"); return;
    }
    ajouterEtape({ a, constrain(b, -90.0f, 90.0f), constrain(fabsf(c), 0.5f, 60.0f),
                   constrain(d, 0.0f, BMAX_mT), (int8_t)(c < 0 ? -1 : 1), 0, 0 }, e);
  } else if (s == "RUN") {
    if (nSeq == 0) { Serial.println("SEQ vide"); return; }
    lancerEtape(0);
  } else if (s == "CLEAR") { nSeq = 0; Serial.println("SEQ effacee"); }
  else if (s == "LIST") {
    const char *ax[] = {"", "X+", "X-", "Y+", "Y-"};
    for (int i = 0; i < nSeq; i++) {
      if (seq[i].grad)
        Serial.printf("%d: grad=%s %g%% B=%.2f %lums\n", i + 1, ax[seq[i].grad], seq[i].f, seq[i].b,
                      (unsigned long)seq[i].duree_ms);
      else
        Serial.printf("%d: dir=(%.1f,%.1f) f=%.2f B=%.2f sens=%d %lums\n", i + 1, seq[i].lacet, seq[i].tangage,
                      seq[i].f, seq[i].b, seq[i].sens, (unsigned long)seq[i].duree_ms);
    }
  } else Serial.println("? SEQ ADD|GRAD|PAUSE|RUN|LIST|CLEAR");
}

float lireHall_mV() {
  float somme = 0;
  for (int i = 0; i < 32; i++) somme += analogReadMilliVolts(PIN_HALL);
  return somme / 32;
}

void calibrerAxe(int axe) {
  if (mode != ARRET) { Serial.println("CALAUTO refusee : couper le champ d'abord (OFF)"); return; }
  if (axe < 0 || axe > 2) { Serial.println("CALAUTO 0, 1 ou 2"); return; }
  const uint32_t pleine = (1 << PWM_BITS) - 1;
  digitalWrite(PIN_EN, HIGH);
  float mesures[2];
  for (int k = 0; k < 2; k++) {
    if (digitalRead(PIN_ARRET) == LOW) { couper("arrêt d'urgence"); return; }
    PWM_WRITE(AXES[axe].rpwm, 2 * axe, k == 0 ? pleine : 0);
    PWM_WRITE(AXES[axe].lpwm, 2 * axe + 1, k == 0 ? 0 : pleine);
    delay(200);                                   // laisser le courant s'établir (L/R)
    mesures[k] = lireHall_mV();
  }
  PWM_WRITE(AXES[axe].rpwm, 2 * axe, 0); PWM_WRITE(AXES[axe].lpwm, 2 * axe + 1, 0);
  digitalWrite(PIN_EN, LOW);
  float mT = fabsf(mesures[0] - mesures[1]) / 2 / HALL_mV_PAR_mT;
  if (!isfinite(mT) || mT < CAL_MIN_mT || mT > CAL_MAX_mT) {
    Serial.println("CALAUTO echec : capteur absent ou mal oriente"); return;
  }
  calib_mT[axe] = mT;
  Serial.printf("CALAUTO axe %d : %.2f mT a 100%%\n", axe, mT);
}

// ---- Surveillance continue du champ (facultative) --------------------
// Un capteur Hall par axe (SS49E alimenté en 3,3 V), lu par un ADS1115 en mode « coup par coup »,
// un axe toutes les 5 ms. Les capteurs peuvent être hors du centre : on ne compare pas des mT absolus
// mais le rapport mesure / consigne à celui relevé par CHAMP REF (bancs et capteurs ne sont jamais identiques).
const uint8_t  ADS_ADRESSE = 0x48;
const float    ADS_mV_PAR_LSB = 0.125f;       // gain ±4,096 V
const float    SONDE_mV_PAR_mT = 9.0f;        // SS49E à 3,3 V (≈ 1,4 mV/G à 5 V, ratiométrique), à confirmer
const float    ECART_MAX = 0.30f;             // écart relatif toléré au rapport de référence
const uint32_t FENETRE_MS = 1000, ECARTS_AVANT_COUPURE = 3;
float  sondeZero_mV[3] = {1650, 1650, 1650}, rapportRef[3] = {0, 0, 0}, rapport[3] = {0, 0, 0};
double sMC[3] = {0, 0, 0}, sCC[3] = {0, 0, 0};          // sommes mesure × consigne et consigne²
uint8_t ecarts[3] = {0, 0, 0};
bool   capteurOk = false, alerteDonnee = false;
uint32_t debutFenetreMs = 0, derniereLectureUs = 0;
int    canalEnCours = -1;
float  consigneLancee = 0;

#if SURVEILLANCE_CHAMP
bool adsEcrire(uint16_t config) {
  Wire.beginTransmission(ADS_ADRESSE);
  Wire.write(0x01); Wire.write(config >> 8); Wire.write(config & 0xFF);
  return Wire.endTransmission() == 0;
}
bool adsLire(int16_t &v) {
  Wire.beginTransmission(ADS_ADRESSE); Wire.write(0x00);
  if (Wire.endTransmission() != 0 || Wire.requestFrom((int)ADS_ADRESSE, 2) != 2) return false;
  v = (int16_t)((Wire.read() << 8) | Wire.read());
  return true;
}
// coup par coup, AINx contre GND, ±4,096 V, 860 échantillons/s, comparateur désactivé
uint16_t adsConfig(int canal) { return 0x8000 | ((0x4 + canal) << 12) | (0x1 << 9) | 0x0100 | (0x7 << 5) | 0x0003; }
#endif

void surveillerChamp() {
#if SURVEILLANCE_CHAMP
  uint32_t now = micros();
  if (now - derniereLectureUs < 5000) return;
  derniereLectureUs = now;
  if (canalEnCours >= 0) {                        // lire la conversion lancée il y a 5 ms
    int16_t brut;
    capteurOk = adsLire(brut);
    if (capteurOk) {
      float b = (brut * ADS_mV_PAR_LSB - sondeZero_mV[canalEnCours]) / SONDE_mV_PAR_mT;
      sMC[canalEnCours] += (double)b * consigneLancee;
      sCC[canalEnCours] += (double)consigneLancee * consigneLancee;
      if (mode == ARRET && fabsf(b) > 2.0f && !alerteDonnee) {
        Serial.printf("ALERTE champ %c=%.1f mT alors que tout est coupe : couper l'alimentation\n", 'X' + canalEnCours, b);
        alerteDonnee = true;
      }
    }
  }
  canalEnCours = (canalEnCours + 1) % 3;
  consigneLancee = consigne_mT[canalEnCours];
  if (!adsEcrire(adsConfig(canalEnCours))) { capteurOk = false; canalEnCours = -1; }
  if (millis() - debutFenetreMs < FENETRE_MS) return;
  debutFenetreMs = millis();
  alerteDonnee = false;
  for (int i = 0; i < 3; i++) {
    if (sCC[i] > 100.0) {                         // assez de consigne pour juger (≈ 1,2 mT efficaces sur 1 s)
      rapport[i] = sMC[i] / sCC[i];
      bool hors = rapportRef[i] > 0 && fabsf(rapport[i] / rapportRef[i] - 1.0f) > ECART_MAX;
      ecarts[i] = hors ? ecarts[i] + 1 : 0;
      if (ecarts[i] >= ECARTS_AVANT_COUPURE && mode != ARRET) {
        Serial.printf("defaut axe %c : rapport %.2f au lieu de %.2f\n", 'X' + i, rapport[i], rapportRef[i]);
        ecarts[i] = 0;
        couper("champ anormal");
      }
    }
    sMC[i] = sCC[i] = 0;
  }
#endif
}

void traiterChamp(const char *reste) {
#if SURVEILLANCE_CHAMP
  char sous[6] = {0};
  sscanf(reste, " %5s", sous);
  String s(sous);
  if (s == "ZERO") {
    if (mode != ARRET) { Serial.println("CHAMP ZERO refusee : couper le champ d'abord (OFF)"); return; }
    for (int i = 0; i < 3; i++) {
      float somme = 0; int n = 0; int16_t brut;
      for (int k = 0; k < 16; k++) {
        if (adsEcrire(adsConfig(i))) { delay(2); if (adsLire(brut)) { somme += brut * ADS_mV_PAR_LSB; n++; } }
      }
      if (n == 0) { Serial.println("CHAMP ZERO echec : ADS1115 absent"); return; }
      sondeZero_mV[i] = somme / n;
    }
    Serial.printf("CHAMP ZERO %.0f %.0f %.0f mV\n", sondeZero_mV[0], sondeZero_mV[1], sondeZero_mV[2]);
  } else if (s == "REF") {
    int ok = 0;
    for (int i = 0; i < 3; i++) if (rapport[i] > 0.05f) { rapportRef[i] = rapport[i]; ok++; }
    if (ok) Serial.printf("CHAMP REF %.2f %.2f %.2f\n", rapportRef[0], rapportRef[1], rapportRef[2]);
    else Serial.println("CHAMP REF refusee : lancer ON quelques secondes d'abord");
  } else {
    Serial.printf("CHAMP capteur=%s rapport=(%.2f,%.2f,%.2f) ref=(%.2f,%.2f,%.2f)\n", capteurOk ? "ok" : "absent",
                  rapport[0], rapport[1], rapport[2], rapportRef[0], rapportRef[1], rapportRef[2]);
  }
#else
  (void)reste;
  Serial.println("CHAMP refusee : surveillance absente (SURVEILLANCE_CHAMP=0, voir nomenclature.md)");
#endif
}

void traiterGrad(const char *reste) {
#if KIT_GRADIENT
  char ax[4] = {0}; float pct = NAN;
  int k = sscanf(reste, " %3s %f", ax, &pct);
  String a(ax);
  int axe = (a == "X+" || a == "X-") ? 0 : (a == "Y+" || a == "Y-") ? 1 : -1;
  // 0,1 % = un pas du PWM 10 bits : en dessous, la consigne n'aurait aucun effet réel.
  // Les patineurs d'interface (GER, scripts/patineur.py) travaillent entre 1 et 15 %.
  if (k < 2 || axe < 0 || !isfinite(pct) || pct < 0.1f || pct > 100) {
    Serial.println("GRAD refusee : GRAD X+|X-|Y+|Y- <0.1 a 100 %>"); return;
  }
  gradAxe = axe; gradSigne = ax[1] == '+' ? 1 : -1; gradFrac = pct / 100.0f;
  if (activer(GRADIENT)) Serial.printf("GRAD %s %g%%\n", ax, pct);
#else
  (void)reste;
  Serial.println("GRAD refusee : kit gradient absent (KIT_GRADIENT=0, voir nomenclature.md)");
#endif
}

void traiter(String l) {
  l.trim(); l.toUpperCase();
  if (l.length() == 0) return;
  if (!(l == "STATUS" || l == "CHAMP")) derniereCommandeMs = millis();   // les lectures d'état n'entretiennent pas le champ
  if (strncmp(l.c_str(), "SEQ", 3) == 0) { traiterSeq(l.c_str() + 3); return; }
  if (strncmp(l.c_str(), "GRAD", 4) == 0) { traiterGrad(l.c_str() + 4); return; }
  if (strncmp(l.c_str(), "CHAMP", 5) == 0) { traiterChamp(l.c_str() + 5); return; }
  char cmd[8] = {0}; float a = 0, b = 0, c = 0;
  int k = sscanf(l.c_str(), "%7s %f %f %f", cmd, &a, &b, &c);
  if ((k >= 2 && !isfinite(a)) || (k >= 3 && !isfinite(b)) || (k >= 4 && !isfinite(c))) {
    Serial.println("valeur refusee (nan/inf)"); return;
  }
  String s(cmd);
  if (s == "ON")          { if (activer(TOURNANT)) Serial.println("ON"); }
  else if (s == "OFF")    { couper("commande"); }
  else if (s == "HOLD")   { if (activer(FIXE)) Serial.println("HOLD"); }
  else if (s == "REV")    { sens = -sens; Serial.printf("sens=%d\n", sens); }
  else if (s == "SENS" && k >= 2 && (a == 1 || a == -1)) { sens = (int)a; Serial.printf("sens=%d\n", sens); }
  else if (s == "F" && k >= 2)   { freqHz = constrain(a, 0.5f, 60.0f); Serial.printf("f=%.2f\n", freqHz); }
  else if (s == "B" && k >= 2)   { amplitude_mT = constrain(a, 0.0f, BMAX_mT); Serial.printf("B=%.2f\n", amplitude_mT); }
  else if (s == "DIR" && k >= 3) { lacet = a; tangage = constrain(b, -90.0f, 90.0f); calculerBase(); Serial.println("DIR ok"); }
  else if (s == "CAL" && k >= 4) {
    if (a < CAL_MIN_mT || a > CAL_MAX_mT || b < CAL_MIN_mT || b > CAL_MAX_mT || c < CAL_MIN_mT || c > CAL_MAX_mT)
      Serial.println("CAL refusee : chaque axe entre 1 et 50 mT");
    else { calib_mT[0] = a; calib_mT[1] = b; calib_mT[2] = c; Serial.println("CAL ok"); }
  }
  else if (s == "STATUS") { afficherEtat(); }
  else if (s == "CALAUTO" && k >= 2) { calibrerAxe((int)a); }
  else Serial.println("? commandes : ON OFF F B DIR REV HOLD GRAD CHAMP CAL CALAUTO SEQ STATUS");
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
#if KIT_GRADIENT
  for (int i = 0; i < 2; i++) {
    PWM_ATTACH(AXES2[i].rpwm, 6 + 2*i, PWM_FREQ, PWM_BITS);
    PWM_ATTACH(AXES2[i].lpwm, 7 + 2*i, PWM_FREQ, PWM_BITS);
  }
#endif
  calculerBase();
#if SURVEILLANCE_CHAMP
  Wire.begin(21, 22);
  Wire.setClock(400000);
#endif
  couper("démarrage");
#if defined(ARDUINO_ARCH_ESP32)
  #if ESP_ARDUINO_VERSION_MAJOR >= 3
    esp_task_wdt_config_t cfg = { .timeout_ms = WDT_S * 1000, .idle_core_mask = 0, .trigger_panic = true };
    esp_task_wdt_reconfigure(&cfg);
  #else
    esp_task_wdt_init(WDT_S, true);
  #endif
  esp_task_wdt_add(NULL);
#endif
  Serial.println("Hélice v1 - champ tournant prêt. Tapez STATUS.");
}

void loop() {
#if defined(ARDUINO_ARCH_ESP32)
  esp_task_wdt_reset();
#endif
  static String ligne;
  static bool tropLongue = false;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') {
      if (tropLongue) Serial.println("ligne trop longue refusee");
      else traiter(ligne);
      ligne = ""; tropLongue = false;
    }
    else if (ligne.length() < LIGNE_MAX) ligne += ch;
    else tropLongue = true;
  }
  if (mode != ARRET && digitalRead(PIN_ARRET) == LOW) couper("arrêt d'urgence");
  if (etapeCourante >= 0) {
    derniereCommandeMs = millis();               // une séquence en cours compte comme une activité
    if (millis() - debutEtapeMs >= seq[etapeCourante].duree_ms) {
      if (etapeCourante + 1 < nSeq) lancerEtape(etapeCourante + 1);
      else couper("séquence terminée");
    }
  }
  if (mode != ARRET && millis() - derniereCommandeMs > DUREE_MAX_MS) couper("délai dépassé");
  surveillerChamp();

  uint32_t now = micros();
  if (now - dernierUs < PERIODE_US) return;
  float dt = (now - dernierUs) * 1e-6f;
  dernierUs = now;
  if (mode == GRADIENT) appliquerGradient();
  charge_s = 0;
  for (int i = 0; i < NB_BOBINES; i++) {
    float q = mode == ARRET ? 0.0f : dutyCarre[i];
    charge_axe[i] += (q - charge_axe[i] / TAU_S) * dt;
    if (charge_axe[i] < 0) charge_axe[i] = 0;
    if (charge_axe[i] > charge_s) charge_s = charge_axe[i];
  }
  if (mode != ARRET && charge_s > CHARGE_COUPURE) couper("budget thermique");
  if (mode == ARRET || mode == GRADIENT) return;

  float cu, sv;
  if (mode == TOURNANT) {
    phase = fmod(phase + 2.0 * M_PI * freqHz * dt * sens, 2.0 * M_PI);
    if (phase < 0) phase += 2.0 * M_PI;
    cu = cos(phase); sv = sin(phase);
  } else {            // FIXE : champ constant selon u
    cu = 1.0f; sv = 0.0f;
  }
  for (int i = 0; i < 3; i++) appliquerAxe(i, amplitude_mT * (cu * u[i] + sv * v[i]));
}
