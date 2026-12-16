// Tests du firmware champ_tournant sur PC : g++ -std=c++17 -I tests/firmware tests/firmware/test_firmware.cpp
#include "Arduino.h"
#include "../../controle/firmware/champ_tournant/champ_tournant_main.cpp"
#include <cassert>
#include <iostream>

static int echecs = 0;
#define VERIFIE(cond, msg) do { if (!(cond)) { std::cerr << "ECHEC: " << msg << " (ligne " << __LINE__ << ")\n"; echecs++; } } while (0)

struct Vec { double x, y, z; double norme() const { return std::sqrt(x*x + y*y + z*z); } };

Vec champ() {   // reconstitue le champ (mT) à partir des rapports cycliques
  Vec v{0, 0, 0}; double *c[3] = {&v.x, &v.y, &v.z};
  for (int i = 0; i < 3; i++) {
    double r = sim::duty[AXES[i].rpwm], l = sim::duty[AXES[i].lpwm];
    *c[i] = (r - l) / 1023.0 * calib_mT[i];
  }
  return v;
}
void avancer(double secondes) {
  uint32_t fin = sim::us + (uint32_t)(secondes * 1e6);
  while (sim::us < fin) { sim::us += 100; loop(); }
}
void envoyer(const char *cmd) { for (const char *p = cmd; *p; p++) sim::rx.push_back(*p); sim::rx.push_back('\n'); avancer(0.001); }
bool tout_coupe() {
  for (auto &d : sim::duty) if (d.second) return false;
  return sim::sorties[PIN_EN] == LOW && sim::sorties[PIN_LED] == LOW;
}
double angle_yz(Vec v) { return std::atan2(v.z, v.y); }

int main() {
  setup();
  VERIFIE(tout_coupe(), "au démarrage le champ doit être coupé");

  envoyer("b 5"); envoyer("F 10"); envoyer("DIR 0 0"); envoyer("ON");
  VERIFIE(sim::sorties[PIN_EN] == HIGH && sim::sorties[PIN_LED] == HIGH, "ON doit activer les ponts et la LED");
  double mini = 1e9, maxi = 0, maxx = 0;
  for (int k = 0; k < 200; k++) { avancer(0.0005); Vec v = champ(); mini = std::min(mini, v.norme()); maxi = std::max(maxi, v.norme()); maxx = std::max(maxx, std::fabs(v.x)); }
  VERIFIE(mini > 4.9 && maxi < 5.1, "amplitude constante de 5 mT");
  VERIFIE(maxx < 0.05, "champ perpendiculaire à l'axe de nage (x)");

  // fréquence : un quart de période (25 ms à 10 Hz) = +90 degrés
  double a0 = angle_yz(champ()); avancer(0.025); double a1 = angle_yz(champ());
  double da = std::remainder(a1 - a0, 2 * M_PI);
  VERIFIE(std::fabs(da - M_PI / 2) < 0.1, "rotation à 10 Hz dans le sens direct");

  envoyer("REV"); a0 = angle_yz(champ()); avancer(0.025); a1 = angle_yz(champ());
  da = std::remainder(a1 - a0, 2 * M_PI);
  VERIFIE(std::fabs(da + M_PI / 2) < 0.1, "REV inverse le sens de rotation");

  envoyer("DIR 90 0"); avancer(0.01);
  maxx = 0; double maxy = 0;
  for (int k = 0; k < 100; k++) { avancer(0.001); Vec v = champ(); maxy = std::max(maxy, std::fabs(v.y)); }
  VERIFIE(maxy < 0.05, "DIR 90 : champ perpendiculaire à y");

  envoyer("HOLD"); Vec h0 = champ(); avancer(0.05); Vec h1 = champ();
  VERIFIE(std::fabs(h0.x - h1.x) + std::fabs(h0.y - h1.y) + std::fabs(h0.z - h1.z) < 1e-9 && h0.norme() > 4.9, "HOLD : champ fixe");

  envoyer("OFF");
  VERIFIE(tout_coupe(), "OFF coupe tout");
  avancer(0.05);
  VERIFIE(tout_coupe(), "rien ne repart tout seul après OFF");

  envoyer("ON"); avancer(0.01);
  sim::entrees[PIN_ARRET] = LOW; avancer(0.002);
  VERIFIE(tout_coupe(), "le bouton d'arrêt d'urgence coupe tout");
  sim::entrees[PIN_ARRET] = HIGH;

  envoyer("ON"); avancer(0.01);
  sim::us += 10u * 60u * 1000000u + 1000000u; loop();
  VERIFIE(tout_coupe(), "coupure automatique après 10 minutes sans commande");

  envoyer("B 100"); VERIFIE(amplitude_mT == BMAX_mT, "B limité à BMAX");
  envoyer("F 1000"); VERIFIE(freqHz == 60.0f, "F limité à 60 Hz");
  envoyer("F 0"); VERIFIE(freqHz == 0.5f, "F minimum 0,5 Hz");
  envoyer("CAL 10 10 10"); VERIFIE(calib_mT[0] == 10.0f, "CAL enregistre la calibration");
  sim::tx.clear(); envoyer("N_IMPORTE"); VERIFIE(sim::tx.find("commandes") != std::string::npos, "aide sur commande inconnue");
  sim::tx.clear(); envoyer("STATUS"); VERIFIE(sim::tx.find("mode=ARRET") != std::string::npos, "STATUS affiche l'état");

  if (echecs) { std::cerr << echecs << " échec(s)\n"; return 1; }
  std::cout << "firmware : tous les tests passent\n";
  return 0;
}
