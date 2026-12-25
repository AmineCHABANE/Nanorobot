"use strict";
const test = require("node:test");
const assert = require("node:assert");
const P = require("./protocole.js");

test("commandes bornées aux limites du firmware", () => {
  assert.strictEqual(P.cmdFrequence(1000), "F 60.00");
  assert.strictEqual(P.cmdFrequence(0), "F 0.50");
  assert.strictEqual(P.cmdChamp(50), "B 12.00");
  assert.strictEqual(P.cmdDirection(-90, 120), "DIR 270.0 90.0");
});

test("angle du cadran : droite 0°, haut 90°, gauche 180°", () => {
  assert.strictEqual(Math.round(P.angleDepuisClic(110, 50, 50, 50)), 0);
  assert.strictEqual(Math.round(P.angleDepuisClic(50, 0, 50, 50)), 90);
  assert.strictEqual(Math.round(P.angleDepuisClic(0, 50, 50, 50)), 180);
});

test("séquence produite par essaim.py acceptée", () => {
  const r = P.validerSequence("SEQ CLEAR\nSEQ ADD 0 0 9.20 2 4663\nSEQ ADD 0 0 -20.08 2 4441\nSEQ ADD 0 0 41.80 2 1680\nSEQ RUN\n# fin");
  assert.deepStrictEqual(r.erreurs, []);
  assert.strictEqual(r.lignes.length, 5);
  assert.strictEqual(r.dureeMs, 4663 + 4441 + 1680);
});

test("séquences dangereuses ou mal formées refusées", () => {
  assert.ok(P.validerSequence("SEQ ADD 0 0 100 2 1000").erreurs.length);
  assert.ok(P.validerSequence("SEQ ADD 0 0 10 20 1000").erreurs.length);
  assert.ok(P.validerSequence("SEQ ADD 0 0 10 2 700000").erreurs.length);
  assert.ok(P.validerSequence("ON").erreurs.length);
  assert.ok(P.validerSequence("SEQ ADD 0 0 dix 2 1000").erreurs.length);
  assert.ok(P.validerSequence("SEQ ADD 0 0 10 2 1000.5").erreurs.length, "durée non entière");
  assert.ok(P.validerSequence("SEQ ADD 0 120 10 2 1000").erreurs.length, "tangage hors bornes");
  assert.ok(P.validerSequence("SEQ ADD 0 0 Infinity 2 1000").erreurs.length, "infini refusé");
});

test("lecture de la ligne STATUS du firmware", () => {
  const s = P.lireStatus("mode=TOURNANT f=10.00Hz B=5.00mT dir=(90.0,0.0) sens=-1 cal=(13.00,13.00,13.00)");
  assert.deepStrictEqual(s, { mode: "TOURNANT", f: 10, b: 5, lacet: 90, tangage: 0, sens: -1 });
});

test("STATUS v0.6 : charge thermique lue", () => {
  const s = P.lireStatus("mode=ARRET f=10.00Hz B=5.00mT dir=(0.0,0.0) sens=1 cal=(13.00,13.00,13.00) charge=42s");
  assert.strictEqual(s.charge, 42);
});

test("mode gradient : commande bornée et séquences gradient", () => {
  assert.strictEqual(P.cmdGradient("x+", 4), "GRAD X+ 4");
  assert.strictEqual(P.cmdGradient("Y-", 0.01), "GRAD Y- 0.1");
  assert.strictEqual(P.cmdGradient("X-", 250), "GRAD X- 100");
  assert.throws(() => P.cmdGradient("Z+", 5));
  const ok = P.validerSequence("SEQ CLEAR\nSEQ GRAD X+ 4 2 300\nSEQ PAUSE 200\nSEQ GRAD Y- 2.5 0 300\nSEQ RUN");
  assert.deepStrictEqual(ok.erreurs, []);
  assert.strictEqual(ok.dureeMs, 800);
  for (const l of ["SEQ GRAD Z+ 4 2 300", "SEQ GRAD X+ 0.05 2 300", "SEQ GRAD X+ 4 20 300", "SEQ GRAD X+ 4 2",
                   "SEQ PAUSE 0", "SEQ PAUSE 1.5", "SEQ GRAD X+ 4 2 700000"])
    assert.ok(P.validerSequence(l).erreurs.length > 0, l);
});
