// Mode gradient (kit gradient) : g++ -std=c++17 -DKIT_GRADIENT=1 -I tests/firmware tests/firmware/test_gradient.cpp
#include "Arduino.h"
#include "../../controle/firmware/champ_tournant/champ_tournant_main.cpp"
#include <cassert>
#include <iostream>

static int echecs = 0;
#define VERIFIE(cond, msg) do { if (!(cond)) { std::cerr << "ECHEC: " << msg << " (ligne " << __LINE__ << ")\n"; echecs++; } } while (0)

double bobine(const Axe &a) { return ((double)sim::duty[a.rpwm] - (double)sim::duty[a.lpwm]) / 1023.0; }
void avancer(double secondes) {
  uint32_t fin = sim::us + (uint32_t)(secondes * 1e6);
  while (sim::us < fin) { sim::us += 100; loop(); }
}
void envoyer(const char *cmd) { for (const char *p = cmd; *p; p++) sim::rx.push_back(*p); sim::rx.push_back('\n'); avancer(0.001); }
bool tout_coupe() {
  for (auto &d : sim::duty) if (d.second) return false;
  return sim::sorties[PIN_EN] == LOW;
}

int main() {
  setup();
  calib_mT[0] = calib_mT[1] = calib_mT[2] = 10.0f;
  // hors gradient, les deux bobines d'un axe portent le même courant (Helmholtz)
  envoyer("B 5"); envoyer("F 10"); envoyer("DIR 90 0"); envoyer("ON");
  double ecart = 0;
  for (int k = 0; k < 100; k++) { avancer(0.001); ecart = std::max(ecart, std::fabs(bobine(AXES[0]) - bobine(AXES2[0]))); }
  VERIFIE(ecart < 1e-3, "champ tournant : les deux bobines de X ensemble");
  envoyer("OFF");

  envoyer("B 2"); envoyer("GRAD X+ 50"); avancer(0.01);
  VERIFIE(mode == GRADIENT, "GRAD X+ 50 active le mode gradient");
  double b1 = bobine(AXES[0]), b2 = bobine(AXES2[0]);
  VERIFIE(std::fabs((b1 + b2) / 2 - 0.2) < 0.01, "partie commune = champ d'orientation 2 mT sur 10");
  VERIFIE(std::fabs((b1 - b2) / 2 - 0.5) < 0.01, "partie opposée = 50 % de gradient");
  VERIFIE(bobine(AXES[1]) == 0 && bobine(AXES[2]) == 0 && bobine(AXES2[1]) == 0, "les autres bobines sont au repos");

  envoyer("GRAD X- 50"); avancer(0.01);
  VERIFIE(bobine(AXES[0]) < bobine(AXES2[0]), "X- inverse le gradient");
  envoyer("B 10"); envoyer("GRAD Y+ 80"); avancer(0.01);
  VERIFIE(std::fabs(bobine(AXES[1])) <= 1.0 && std::fabs(bobine(AXES2[1])) <= 1.0, "aucune bobine au-delà de 100 %");
  VERIFIE(std::fabs(bobine(AXES[1]) - 1.0) < 0.01 && std::fabs(bobine(AXES2[1]) + 0.6) < 0.01,
          "champ d'orientation réduit à 20 % pour laisser 80 % au gradient");
  sim::tx.clear(); envoyer("STATUS");
  VERIFIE(sim::tx.find("gradient axe=Y+ 80% soit 0.25 T/m") != std::string::npos, "STATUS donne le gradient en T/m");

  sim::tx.clear(); envoyer("GRAD Z+ 50");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "axe Z refusé (pas de kit sur Z)");
  sim::tx.clear(); envoyer("GRAD X+ 150");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "plus de 100 % refusé");
  sim::tx.clear(); envoyer("GRAD X+ 0.05");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "moins d'un pas de PWM (0,1 %) refusé");
  sim::tx.clear(); envoyer("GRAD X+ 2.5"); avancer(0.01);
  VERIFIE(mode == GRADIENT && std::fabs(gradFrac - 0.025f) < 1e-6 && sim::tx.find("GRAD X+ 2.5%") != std::string::npos,
          "réglage fin accepté pour les patineurs d'interface (GER)");
  sim::tx.clear(); envoyer("GRAD X+ NAN");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "nan refusé");

  envoyer("OFF");
  VERIFIE(tout_coupe(), "OFF coupe aussi les bobines du kit");
  envoyer("GRAD X+ 60"); avancer(0.01);
  sim::entrees[PIN_ARRET] = LOW; avancer(0.002); sim::entrees[PIN_ARRET] = HIGH;
  VERIFIE(tout_coupe(), "l'arrêt d'urgence coupe le mode gradient");

  // budget thermique par bobine : une bobine à 100 % coupe vers 8 min
  for (auto &c : charge_axe) { c = 0; }
  envoyer("B 10"); envoyer("GRAD X+ 100");
  bool coupe = false; double t = 0;
  while (t < 900 && !coupe) { avancer(1.0); t += 1.0; if ((int)t % 30 == 0) envoyer("F 10"); coupe = mode == ARRET; }
  VERIFIE(coupe && t > 420 && t < 540, "budget thermique actif en mode gradient");
  // à 80 % sur la bobine la plus chargée, régime établi 300 × 0,64 = 192 < 240 : pas de coupure
  avancer(400.0);
  for (auto &c : charge_axe) { c = 0; }
  envoyer("B 0"); envoyer("GRAD X+ 80");
  for (int i = 0; i < 9; i++) { avancer(60.0); envoyer("F 10"); }
  VERIFIE(mode == GRADIENT, "à 80 %, pas de coupure thermique");


  // séquences avec étapes gradient et pauses (patineur GER : tirer, glisser, tourner)
  envoyer("OFF"); avancer(700.0); for (auto &c : charge_axe) { c = 0; }
  envoyer("SEQ CLEAR");
  envoyer("SEQ GRAD X+ 4 2 300");
  envoyer("SEQ PAUSE 200");
  envoyer("SEQ GRAD Y- 2.5 0 300");
  envoyer("SEQ ADD 0 0 10 5 100");
  sim::tx.clear(); envoyer("SEQ LIST");
  VERIFIE(sim::tx.find("1: grad=X+ 4% B=2.00 300ms") != std::string::npos, "SEQ LIST décrit une étape gradient");
  VERIFIE(sim::tx.find("3: grad=Y- 2.5% B=0.00 300ms") != std::string::npos, "réglage fin conservé dans la séquence");
  envoyer("SEQ RUN"); avancer(0.01);
  VERIFIE(mode == GRADIENT && gradAxe == 0 && gradSigne == 1 && std::fabs(gradFrac - 0.04f) < 1e-6,
          "étape 1 : gradient X+ 4 %");
  VERIFIE(std::fabs(bobine(AXES[0]) - 0.24) < 0.01 && std::fabs(bobine(AXES2[0]) - 0.16) < 0.01,
          "commun 0,2 ± gradient 0,04 sur les deux bobines de X");
  avancer(0.35);
  VERIFIE(mode == TOURNANT && amplitude_mT == 0.0f, "étape 2 : pause, champ nul");
  VERIFIE(std::fabs(bobine(AXES[0])) < 1e-3 && std::fabs(bobine(AXES2[0])) < 1e-3, "pause : aucun courant");
  avancer(0.2);
  VERIFIE(mode == GRADIENT && gradAxe == 1 && gradSigne == -1, "étape 3 : gradient Y-");
  VERIFIE(std::fabs(bobine(AXES[1]) + 0.025) < 0.01 && std::fabs(bobine(AXES2[1]) - 0.025) < 0.01,
          "Y- sans champ d'orientation : courants opposés");
  avancer(0.3);
  VERIFIE(mode == TOURNANT && freqHz == 10.0f && amplitude_mT == 5.0f, "étape 4 : retour au champ tournant");
  avancer(0.2);
  VERIFIE(mode == ARRET && tout_coupe(), "fin de séquence : tout coupé, kit compris");
  for (const char *mauvais : {"SEQ GRAD Z+ 5 0 100", "SEQ GRAD X+ 0.05 0 100", "SEQ GRAD X+ 150 0 100",
                              "SEQ GRAD X+ 5 nan 100", "SEQ GRAD X+ 5 -1 100", "SEQ GRAD X+ 5"}) {
    sim::tx.clear(); envoyer(mauvais);
    VERIFIE(sim::tx.find("refusee") != std::string::npos, mauvais);
  }
  sim::tx.clear(); envoyer("SEQ GRAD X+ 5 0 700000");
  VERIFIE(sim::tx.find("duree refusee") != std::string::npos, "durée totale bornée aussi pour les étapes gradient");
  sim::tx.clear(); envoyer("SEQ PAUSE -5");
  VERIFIE(sim::tx.find("duree refusee") != std::string::npos, "pause négative refusée");
  envoyer("SEQ CLEAR"); envoyer("SEQ GRAD X+ 50 0 60000"); envoyer("SEQ RUN"); avancer(0.01);
  sim::entrees[PIN_ARRET] = LOW; avancer(0.002); sim::entrees[PIN_ARRET] = HIGH;
  VERIFIE(tout_coupe() && etapeCourante == -1, "l'arrêt d'urgence interrompt une séquence gradient");

  if (echecs) { std::cerr << echecs << " échec(s)\n"; return 1; }
  std::cout << "gradient : tous les tests passent\n";
  return 0;
}
