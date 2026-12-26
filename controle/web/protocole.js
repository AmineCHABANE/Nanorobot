// Protocole texte du firmware champ_tournant : fonctions pures, testées avec `node --test`.
"use strict";

const LIMITES = { fMin: 0.5, fMax: 60, bMax: 12, seqMax: 32, dureeMaxMs: 10 * 60 * 1000 };

function borne(x, a, b) { return Math.min(b, Math.max(a, x)); }

function cmdFrequence(hz) { return `F ${borne(+hz, LIMITES.fMin, LIMITES.fMax).toFixed(2)}`; }
function cmdChamp(mT) { return `B ${borne(+mT, 0, LIMITES.bMax).toFixed(2)}`; }
function cmdDirection(lacetDeg, tangageDeg) {
  const l = ((+lacetDeg % 360) + 360) % 360;
  return `DIR ${l.toFixed(1)} ${borne(+tangageDeg, -90, 90).toFixed(1)}`;
}

// Mode gradient (kit gradient) : axe X+ X- Y+ Y-, pourcentage de 0,1 à 100 (un pas du PWM 10 bits).
const AXES_GRAD = ["X+", "X-", "Y+", "Y-"];
function cmdGradient(axe, pourcent) {
  const a = String(axe).toUpperCase();
  if (!AXES_GRAD.includes(a)) throw new Error("axe du gradient : X+, X-, Y+ ou Y-");
  const p = Math.round(borne(+pourcent, 0.1, 100) * 10) / 10;
  return `GRAD ${a} ${p}`;
}

// Angle (degrés, sens trigonométrique, 0 = droite) d'un clic sur le cadran, y écran vers le bas.
function angleDepuisClic(x, y, cx, cy) {
  return ((Math.atan2(cy - y, x - cx) * 180 / Math.PI) + 360) % 360;
}

// Vérifie un bloc de séquence collé par l'utilisateur. Renvoie {lignes, erreurs, dureeMs}.
function validerSequence(texte) {
  const lignes = [], erreurs = []; let dureeMs = 0, etapes = 0;
  texte.split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith("#")).forEach((l, i) => {
    const m = l.toUpperCase().split(/\s+/);
    if (m[0] !== "SEQ") { erreurs.push(`ligne ${i + 1} : doit commencer par SEQ`); return; }
    if (m[1] === "ADD") {
      if (m.length !== 7 || m.slice(2).some(v => !Number.isFinite(+v))) { erreurs.push(`ligne ${i + 1} : SEQ ADD lacet tangage Hz mT ms`); return; }
      const t = +m[3], f = Math.abs(+m[4]), b = +m[5], ms = +m[6];
      if (t < -90 || t > 90) erreurs.push(`ligne ${i + 1} : tangage hors -90 à 90°`);
      if (f < LIMITES.fMin || f > LIMITES.fMax) erreurs.push(`ligne ${i + 1} : fréquence hors 0,5-60 Hz`);
      if (b < 0 || b > LIMITES.bMax) erreurs.push(`ligne ${i + 1} : champ hors 0-12 mT`);
      if (!(ms > 0) || !Number.isInteger(ms)) erreurs.push(`ligne ${i + 1} : durée invalide (millisecondes entières)`);
      dureeMs += ms; etapes++;
    } else if (m[1] === "GRAD") {
      if (m.length !== 6 || !AXES_GRAD.includes(m[2]) || m.slice(3).some(v => !Number.isFinite(+v))) {
        erreurs.push(`ligne ${i + 1} : SEQ GRAD X+|X-|Y+|Y- % mT ms`); return;
      }
      const p = +m[3], b = +m[4], ms = +m[5];
      if (p < 0.1 || p > 100) erreurs.push(`ligne ${i + 1} : gradient hors 0,1-100 %`);
      if (b < 0 || b > LIMITES.bMax) erreurs.push(`ligne ${i + 1} : champ hors 0-12 mT`);
      if (!(ms > 0) || !Number.isInteger(ms)) erreurs.push(`ligne ${i + 1} : durée invalide (millisecondes entières)`);
      dureeMs += ms; etapes++;
    } else if (m[1] === "PAUSE") {
      const ms = +m[2];
      if (m.length !== 3 || !(ms > 0) || !Number.isInteger(ms)) { erreurs.push(`ligne ${i + 1} : SEQ PAUSE ms`); return; }
      dureeMs += ms; etapes++;
    } else if (!["RUN", "CLEAR", "LIST"].includes(m[1])) { erreurs.push(`ligne ${i + 1} : ${m[1]} inconnu`); return; }
    const ligne = m.join(" ");
    if (ligne.length > 64) erreurs.push(`ligne ${i + 1} : plus de 64 caractères`);
    lignes.push(ligne);
  });
  if (etapes > LIMITES.seqMax) erreurs.push(`plus de ${LIMITES.seqMax} étapes`);
  if (dureeMs > LIMITES.dureeMaxMs) erreurs.push("séquence de plus de 10 minutes");
  return { lignes, erreurs, dureeMs };
}

// Lit une ligne STATUS du firmware.
function lireStatus(ligne) {
  const m = /mode=(\w+) f=([\d.]+)Hz B=([\d.]+)mT dir=\(([-\d.]+),([-\d.]+)\) sens=(-?1)/.exec(ligne);
  if (!m) return null;
  const r = { mode: m[1], f: +m[2], b: +m[3], lacet: +m[4], tangage: +m[5], sens: +m[6] };
  const c = /charge=([\d.]+)s/.exec(ligne);       // firmware v0.6 : budget thermique
  if (c) r.charge = +c[1];
  return r;
}

if (typeof module !== "undefined") module.exports = { LIMITES, AXES_GRAD, cmdGradient, cmdFrequence, cmdChamp, cmdDirection, angleDepuisClic, validerSequence, lireStatus };
