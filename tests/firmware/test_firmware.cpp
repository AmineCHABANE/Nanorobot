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

  envoyer("SENS -1"); VERIFIE(sens == -1, "SENS -1 fixe le sens");
  envoyer("SENS -1"); VERIFIE(sens == -1, "SENS est absolu (pas une bascule)");
  envoyer("SENS 3"); VERIFIE(sens == -1, "SENS refuse une valeur autre que 1 ou -1");
  envoyer("SENS 1"); VERIFIE(sens == 1, "SENS 1");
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

  // ---- séquences --------------------------------------------------
  calib_mT[0] = calib_mT[1] = calib_mT[2] = 13.0f;
  envoyer("SEQ CLEAR");
  envoyer("SEQ ADD 0 0 10 5 100");
  envoyer("SEQ ADD 90 0 -20 3 200");
  sim::tx.clear(); envoyer("SEQ LIST");
  VERIFIE(sim::tx.find("2: dir=(90.0,0.0) f=20.00 B=3.00 sens=-1 200ms") != std::string::npos, "SEQ LIST décrit les étapes");
  envoyer("SEQ RUN");
  VERIFIE(mode == TOURNANT && freqHz == 10.0f && amplitude_mT == 5.0f, "SEQ RUN lance l'étape 1");
  avancer(0.12);
  VERIFIE(mode == TOURNANT && freqHz == 20.0f && sens == -1 && lacet == 90.0f, "passage à l'étape 2 après 100 ms");
  double maxb = 0; for (int k = 0; k < 50; k++) { avancer(0.001); maxb = std::max(maxb, champ().norme()); }
  VERIFIE(maxb > 2.9 && maxb < 3.1, "amplitude de l'étape 2 appliquée");
  avancer(0.2);
  VERIFIE(tout_coupe(), "fin de séquence : tout est coupé");
  envoyer("SEQ RUN"); avancer(0.01);
  sim::entrees[PIN_ARRET] = LOW; avancer(0.002); sim::entrees[PIN_ARRET] = HIGH;
  VERIFIE(tout_coupe() && etapeCourante == -1, "l'arrêt d'urgence interrompt la séquence");
  avancer(0.5);
  VERIFIE(tout_coupe(), "la séquence ne reprend pas après l'arrêt d'urgence");
  sim::tx.clear(); envoyer("SEQ ADD 0 0 10 5 700000");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "séquence plus longue que 10 min refusée");

  // ---- calibration automatique -------------------------------------
  for (int a = 0; a < 3; a++) {
    sim::axe_capteur = a; char cmd[16]; snprintf(cmd, sizeof cmd, "CALAUTO %d", a); envoyer(cmd);
    VERIFIE(std::fabs(calib_mT[a] - sim::vraie_calib[a]) < 0.05, "CALAUTO retrouve la vraie calibration de l'axe");
  }
  VERIFIE(tout_coupe(), "rien n'est alimenté après la calibration");
  envoyer("B 5"); envoyer("DIR 0 0"); envoyer("ON");
  double mn = 1e9, mx = 0;
  for (int k = 0; k < 200; k++) {
    avancer(0.0005);
    double by = ((double)sim::duty[27] - sim::duty[14]) / 1023.0 * sim::vraie_calib[1];
    double bz = ((double)sim::duty[18] - sim::duty[19]) / 1023.0 * sim::vraie_calib[2];
    double b = std::sqrt(by * by + bz * bz); mn = std::min(mn, b); mx = std::max(mx, b);
  }
  VERIFIE(mn > 4.9 && mx < 5.1, "après calibration le vrai champ fait bien 5 mT malgré des bobines inégales");
  sim::tx.clear(); envoyer("CALAUTO 0");
  VERIFIE(sim::tx.find("refusee") != std::string::npos, "CALAUTO refusée pendant que le champ tourne");
  envoyer("OFF");
  sim::axe_capteur = 0; double sauve = sim::vraie_calib[0]; sim::vraie_calib[0] = 0;
  sim::tx.clear(); envoyer("CALAUTO 0");
  VERIFIE(sim::tx.find("echec") != std::string::npos, "capteur absent détecté");
  sim::vraie_calib[0] = sauve;

  // ---- durcissement v0.6 -------------------------------------------
  calib_mT[0] = calib_mT[1] = calib_mT[2] = 13.0f;
  sim::tx.clear(); envoyer("CAL 0 0 0");
  VERIFIE(calib_mT[0] == 13.0f && sim::tx.find("refusee") != std::string::npos, "CAL 0 refusée (sinon pleine puissance)");
  envoyer("CAL 100 10 10"); VERIFIE(calib_mT[0] == 13.0f, "CAL au-delà de 50 mT refusée");
  envoyer("B 5"); sim::tx.clear(); envoyer("B NAN");
  VERIFIE(amplitude_mT == 5.0f && sim::tx.find("refusee") != std::string::npos, "B nan refusé");
  envoyer("F INF"); VERIFIE(freqHz == 0.5f || std::isfinite(freqHz), "F inf refusé");
  float f_avant = freqHz; envoyer("F INF"); VERIFIE(freqHz == f_avant, "F inf ne change rien");
  envoyer("SEQ CLEAR"); sim::tx.clear(); envoyer("SEQ GRAD X+ 5 0 100");
  VERIFIE(sim::tx.find("kit gradient absent") != std::string::npos && nSeq == 0, "SEQ GRAD refusé sans le kit");
  envoyer("SEQ CLEAR"); sim::tx.clear(); envoyer("SEQ ADD 0 0 NAN 5 100");
  VERIFIE(nSeq == 0, "SEQ ADD avec nan refusée");
  sim::tx.clear(); envoyer("B 1                                                                    0");
  VERIFIE(amplitude_mT == 5.0f && sim::tx.find("trop longue") != std::string::npos, "ligne trop longue refusée, pas tronquée");
  envoyer("F 10"); envoyer("ON");
  for (int i = 0; i < 20; i++) { sim::us += 40u * 1000000u; envoyer("STATUS"); }
  VERIFIE(tout_coupe(), "STATUS n'empêche pas la coupure au bout de 10 min");
  // budget thermique par bobine (v0.9)
  auto refroidir = [] { for (int i = 0; i < 3; i++) charge_axe[i] = 0; charge_s = 0; };
  envoyer("CAL 12 12 12"); envoyer("DIR 0 0");
  refroidir(); envoyer("B 12"); envoyer("HOLD");
  bool coupe = false; double t = 0;
  while (t < 600 && !coupe) { avancer(1.0); t += 1.0; if ((int)t % 30 == 0) envoyer("B 12"); coupe = mode == ARRET; }
  VERIFIE(coupe && t > 420 && t < 540, "HOLD à 100 % sur une bobine : coupure vers 8 min");
  sim::tx.clear(); envoyer("ON");
  VERIFIE(mode == ARRET && sim::tx.find("chaudes") != std::string::npos, "ON refusé tant que la bobine est chaude");
  avancer(400.0);
  envoyer("ON"); VERIFIE(mode == TOURNANT, "ON accepté après refroidissement");
  envoyer("OFF");
  refroidir(); envoyer("B 12"); envoyer("F 10"); envoyer("ON");
  for (int i = 0; i < 18; i++) { avancer(30.0); envoyer("F 10"); }
  VERIFIE(mode == TOURNANT, "champ tournant à pleine amplitude : chaque bobine ne chauffe qu'à moitié, pas de coupure en 9 min");
  envoyer("OFF");
  // défaut corrigé : l'ancien budget (B/BMAX)² ignorait une bobine faible poussée à 100 %
  refroidir(); envoyer("CAL 12 6 12"); envoyer("B 6"); envoyer("HOLD");
  coupe = false; t = 0;
  while (t < 600 && !coupe) { avancer(1.0); t += 1.0; if ((int)t % 30 == 0) envoyer("B 6"); coupe = mode == ARRET; }
  VERIFIE(coupe && t < 540, "bobine faible à 100 % (B = 6 mT seulement) : coupée elle aussi");
  refroidir(); envoyer("CAL 13 13 13"); envoyer("B 5"); envoyer("ON");
  for (int i = 0; i < 9; i++) { avancer(60.0); envoyer("F 10"); }
  VERIFIE(mode == TOURNANT, "à 5 mT le budget thermique ne coupe pas");
  envoyer("OFF");
#if !KIT_GRADIENT
  sim::tx.clear(); envoyer("GRAD X+ 50");
  VERIFIE(mode == ARRET && sim::tx.find("kit gradient absent") != std::string::npos, "GRAD refusé sans le kit");
#endif

  if (echecs) { std::cerr << echecs << " échec(s)\n"; return 1; }
  std::cout << "firmware : tous les tests passent\n";
  return 0;
}
