// Simulateur minimal de l'API Arduino-ESP32 pour tester le firmware sur PC.
#pragma once
#include <cmath>
#include <cstdio>
#include <cstdarg>
#include <cstdint>
#include <cstring>
#include <string>
#include <deque>
#include <map>
#include <algorithm>

#ifndef M_PI                      // MinGW (Windows) en -std=c++17 ne le définit pas
#define M_PI 3.14159265358979323846
#endif
#define ESP_ARDUINO_VERSION_MAJOR 3
#define OUTPUT 1
#define INPUT_PULLUP 2
#define HIGH 1
#define LOW 0
#define radians(d) ((d) * M_PI / 180.0)
template <class T, class L, class H> T constrain(T x, L a, H b) { return x < a ? (T)a : (x > b ? (T)b : x); }

namespace sim {
  inline uint32_t us = 0;
  inline std::map<int, int> sorties, entrees, mode;
  inline std::map<int, uint32_t> duty;
  inline std::deque<char> rx;
  inline std::string tx;
  inline int axe_capteur = 0;                  // axe selon lequel le capteur Hall est orienté
  inline double vraie_calib[3] = {11.0, 12.5, 9.0};   // mT réels à 100 %, inconnus du firmware
  inline int rpwm[3] = {25, 27, 18}, lpwm[3] = {26, 14, 19};
}
inline uint32_t micros() { return sim::us; }
inline uint32_t millis() { return sim::us / 1000; }
inline void pinMode(int p, int m) { sim::mode[p] = m; if (m == INPUT_PULLUP && !sim::entrees.count(p)) sim::entrees[p] = HIGH; }
inline void digitalWrite(int p, int v) { sim::sorties[p] = v; }
inline int digitalRead(int p) { return sim::entrees.count(p) ? sim::entrees[p] : HIGH; }
inline bool ledcAttach(int p, uint32_t, uint8_t) { sim::duty[p] = 0; return true; }
inline bool ledcWrite(int p, uint32_t d) { sim::duty[p] = d; return true; }
inline void delay(uint32_t ms) { sim::us += ms * 1000; }
inline uint32_t analogReadMilliVolts(int) {   // SS49E : 1650 mV au repos, 18 mV/mT, petit bruit
  int a = sim::axe_capteur;
  double b = ((double)sim::duty[sim::rpwm[a]] - (double)sim::duty[sim::lpwm[a]]) / 1023.0 * sim::vraie_calib[a];
  if (sim::sorties[33] != 1) b = 0;
  static int k = 0; k++;
  return (uint32_t)(1650 + 18.0 * b + ((k * 7) % 5 - 2));
}

class String {
 public:
  std::string s;
  String() {}
  String(const char *c) : s(c) {}
  void trim() { auto b = s.find_first_not_of(" \t\r\n"); auto e = s.find_last_not_of(" \t\r\n");
                s = b == std::string::npos ? "" : s.substr(b, e - b + 1); }
  void toUpperCase() { for (auto &c : s) c = toupper((unsigned char)c); }
  unsigned length() const { return s.size(); }
  const char *c_str() const { return s.c_str(); }
  String &operator+=(char c) { s += c; return *this; }
  String &operator=(const char *c) { s = c; return *this; }
  bool operator==(const char *c) const { return s == c; }
  bool operator==(const String &o) const { return s == o.s; }
};

struct SerieSimulee {
  void begin(int) {}
  int available() { return (int)sim::rx.size(); }
  int read() { char c = sim::rx.front(); sim::rx.pop_front(); return c; }
  void printf(const char *f, ...) { char b[256]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); sim::tx += b; }
  void println(const char *t) { sim::tx += t; sim::tx += "\n"; }
};
inline SerieSimulee Serial;
