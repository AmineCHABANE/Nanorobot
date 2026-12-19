// Surveillance continue du champ : g++ -std=c++17 -DSURVEILLANCE_CHAMP=1 -I tests/firmware tests/firmware/test_champ.cpp
#include "Arduino.h"
#include "../../controle/firmware/champ_tournant/champ_tournant_main.cpp"
#include <iostream>

static int echecs = 0;
#define VERIFIE(cond, msg) do { if (!(cond)) { std::cerr << "ECHEC: " << msg << " (ligne " << __LINE__ << ")\n"; echecs++; } } while (0)
void avancer(double secondes) {
  uint32_t fin = sim::us + (uint32_t)(secondes * 1e6);
  while (sim::us < fin) { sim::us += 100; loop(); }
}
void envoyer(const char *cmd) { for (const char *p = cmd; *p; p++) sim::rx.push_back(*p); sim::rx.push_back('\n'); avancer(0.001); }

int main() {
  setup();
  calib_mT[0] = 11.0f; calib_mT[1] = 12.5f; calib_mT[2] = 9.0f;     // = vraie calibration du simulateur
  sim::tx.clear(); envoyer("CHAMP ZERO");
  VERIFIE(std::fabs(sondeZero_mV[0] - 1640) < 2 && std::fabs(sondeZero_mV[2] - 1652) < 2, "CHAMP ZERO mesure les décalages");
  envoyer("ON");
  sim::tx.clear(); envoyer("CHAMP ZERO");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "CHAMP ZERO refusé champ allumé");

  // champ tournant autour de x (DIR 0 0) : Y et Z travaillent
  envoyer("B 5"); envoyer("F 5"); envoyer("DIR 0 0"); envoyer("ON");
  avancer(2.5);
  VERIFIE(std::fabs(rapport[1] - 0.55) < 0.06 && std::fabs(rapport[2] - 0.5) < 0.06, "rapport mesure / consigne = facteur du capteur");
  sim::tx.clear(); envoyer("CHAMP REF");
  VERIFIE(rapportRef[1] > 0.4 && rapportRef[2] > 0.4 && sim::tx.find("CHAMP REF") != std::string::npos, "CHAMP REF enregistre");
  avancer(5.0); envoyer("F 5");
  VERIFIE(mode == TOURNANT, "champ normal : pas de coupure");

  // la bobine Z perd la moitié de son courant (connexion, pont) : coupure en quelques secondes
  sim::panne[2] = 0.5;
  bool coupe = false; double t = 0;
  while (t < 8 && !coupe) { avancer(0.5); t += 0.5; coupe = mode == ARRET; }
  VERIFIE(coupe && t >= 2.5, "défaut de la bobine Z détecté et champ coupé");
  VERIFIE(sim::tx.find("defaut axe Z") != std::string::npos, "le défaut est nommé");
  sim::panne[2] = 1;

  // champ présent alors que tout est coupé : alerte
  sim::tx.clear(); sim::champ_parasite[1] = 4.0; avancer(0.2);
  VERIFIE(sim::tx.find("ALERTE champ Y") != std::string::npos, "champ parasite signalé");
  size_t n1 = sim::tx.size(); avancer(0.3);
  VERIFIE(sim::tx.size() == n1, "une seule alerte par seconde");
  sim::champ_parasite[1] = 0;

  // capteur absent : signalé, le champ marche quand même
  sim::ads_present = false; avancer(1.2);
  sim::tx.clear(); envoyer("CHAMP");
  VERIFIE(sim::tx.find("capteur=absent") != std::string::npos, "capteur absent signalé");
  envoyer("ON"); avancer(3.0);
  VERIFIE(mode == TOURNANT, "sans capteur, pas de coupure intempestive");
  envoyer("OFF");

  if (echecs) { std::cerr << echecs << " échec(s)\n"; return 1; }
  std::cout << "surveillance du champ : tous les tests passent\n";
  return 0;
}
