/* L'accueil animé. Chargé par `www/accueil.html` seul.
 *
 * Tout le texte est déjà dans le HTML servi : ce script ne fait que l'animer. Il pose `.js` sur
 * l'enveloppe, et c'est cette classe qui autorise la feuille à cacher ce qui attend une animation ;
 * sans script, rien n'est caché. Sous mouvement réduit, chaque animation saute à son état final.
 */
(() => {
  'use strict';
  const racine = document.getElementById('ol-a');
  if (!racine) return;
  racine.classList.add('js');
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const attendre = (ms) => new Promise((r) => setTimeout(r, calme ? 0 : ms));
  const borne = (x) => Math.min(1, Math.max(0, x));

  // Titres lettre à lettre (mot par mot pour garder les césures). Le texte vient du serveur ; on
  // le recompose en nœuds, jamais en HTML.
  $$('[data-lettres]', racine).forEach((h) => {
    let i = 0;
    const mots = h.textContent.trim().split(/\s+/);
    h.textContent = '';
    mots.forEach((mot, n) => {
      const bloc = document.createElement('span');
      bloc.style.cssText = 'display:inline-block;white-space:nowrap';
      for (const c of mot) {
        const l = document.createElement('span');
        l.className = 'l';
        l.style.transitionDelay = `${i++ * 18}ms`;
        l.textContent = c;
        bloc.appendChild(l);
      }
      h.appendChild(bloc);
      if (n < mots.length - 1) h.appendChild(document.createTextNode(' '));
    });
  });

  // Révélations et compteurs (le chiffre servi est déjà le bon : on ne fait que le rejouer).
  function compterJusqua(el) {
    const fin = +el.dataset.compte;
    if (calme || !fin) return;
    const t0 = performance.now();
    const pas = (t) => {
      const k = Math.min(1, (t - t0) / 1600);
      el.textContent = Math.round(fin * (1 - Math.pow(1 - k, 4)));
      if (k < 1) requestAnimationFrame(pas);
    };
    requestAnimationFrame(pas);
  }
  const obs = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    e.target.classList.add('vue');
    obs.unobserve(e.target);
    $$('[data-compte]', e.target).forEach(compterJusqua);
  }), { threshold: 0.18 });
  $$('.revele, [data-lettres]', racine).forEach((el) => obs.observe(el));

  // Barre flottante, progression, section active, grand mot du pied.
  const barre = document.getElementById('ol-entete');
  const prog = $('#progression');
  const liens = $$('.ol-nav a[href^="/accueil#"]');
  const geant = document.getElementById('ol-pied-geant');
  function auDefilement() {
    const y = scrollY;
    const h = document.documentElement.scrollHeight - innerHeight;
    if (barre) barre.classList.toggle('ol-defile', y > 40);
    prog.style.setProperty('--p', h ? y / h : 0);
    let actif = null;
    liens.forEach((a) => {
      const s = document.getElementById(a.hash.slice(1));
      if (s && s.getBoundingClientRect().top < innerHeight * 0.4) actif = a;
    });
    liens.forEach((a) => a.classList.toggle('ol-actif', a === actif));
    if (geant) {
      const r = geant.getBoundingClientRect();
      geant.style.setProperty('--rempli', `${(borne((innerHeight - r.top) / (r.height + innerHeight * 0.3)) * 100).toFixed(1)}%`);
    }
    orbite();
    boucle();
  }
  addEventListener('scroll', auDefilement, { passive: true });

  // Orbite pilotée par le défilement : trois constats, cinq domaines qui s'écartent du centre.
  const sectionOrbite = $('#vision');
  const orb = $('#orbite');
  const constats = $$('#constats .constat');
  const rayons = $('#rayons');
  const angles = [-90, -18, 54, 126, 198];
  function orbite() {
    if (innerWidth < 900) { orb.style.setProperty('--p', 1); return; }
    const r = sectionOrbite.getBoundingClientRect();
    const k = borne(-r.top / (r.height - innerHeight));
    const p = calme ? 1 : borne((innerHeight * 0.95 - r.top) / (innerHeight * 1.05));
    orb.style.setProperty('--p', p.toFixed(3));
    const n = Math.min(2, Math.floor(k * 3));
    constats.forEach((c, i) => c.classList.toggle('actif', i === n));
    rayons.innerHTML = angles.map((a) => {
      const t = (a * Math.PI) / 180;
      const d = 76 * p;
      return `<line x1="0" y1="0" x2="${(Math.cos(t) * d).toFixed(1)}" y2="${(Math.sin(t) * d).toFixed(1)}"/>`;
    }).join('');
  }

  // Boucle : le trait se dessine au défilement, les étapes s'allument.
  const bSec = $('#boucle-section');
  const bou = $('#boucle');
  const pasB = $$('#boucle .pas');
  function boucle() {
    const r = bSec.getBoundingClientRect();
    const k = borne((innerHeight * 0.85 - r.top) / (innerHeight * 0.9));
    bou.style.setProperty('--p', calme ? 1 : k.toFixed(3));
    pasB.forEach((p, i) => p.classList.toggle('allume', calme || k >= i / 3 - 0.02));
  }

  // Inclinaison de la fenêtre de code à la souris.
  const fen = $('#fenetre');
  const scene = $('#scene');
  if (!calme) {
    scene.addEventListener('pointermove', (e) => {
      const b = scene.getBoundingClientRect();
      const x = (e.clientX - b.left) / b.width - 0.5;
      const y = (e.clientY - b.top) / b.height - 0.5;
      fen.style.transform = `rotateY(${x * 12}deg) rotateX(${-y * 10}deg)`;
    });
    scene.addEventListener('pointerleave', () => { fen.style.transform = ''; });
  }

  // Onglets qui avancent seuls ; un clic reprend la main.
  const onglets = $$('#onglets .onglet');
  const vues = $$('.vue-atout', racine);
  const titreEcran = $('#ecran-titre');
  let courant = 0;
  let minuteur;
  function montrer(i) {
    courant = i;
    onglets.forEach((o, j) => {
      o.classList.toggle('actif', j === i);
      o.setAttribute('aria-pressed', String(j === i));
      const g = $('.jauge', o);
      g.style.animation = 'none';
      void g.offsetWidth;
      g.style.animation = '';
    });
    vues.forEach((v, j) => v.classList.toggle('actif', j === i));
    titreEcran.textContent = onglets[i].dataset.titre;
    clearTimeout(minuteur);
    if (!calme) minuteur = setTimeout(() => montrer((courant + 1) % onglets.length), 6000);
  }
  onglets.forEach((o, i) => o.addEventListener('click', () => montrer(i)));
  montrer(0);

  // Scénario du héros, lu dans les données servies (`public/site/scenario.json`).
  const scenario = JSON.parse(document.getElementById('ol-scenario').textContent);
  const echapper = (t) => t.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  // Coloration minimale, sur du texte déjà échappé : commentaires, chaînes, mots-clés.
  function colorer(ligne) {
    const e = echapper(ligne);
    if (/^\s*#/.test(e)) return `<span class="c-com">${e}</span>`;
    return e
      .replace(/(f?"[^"]*")/g, '<span class="c-ch">$1</span>')
      .replace(/\b(def|return)\b/g, '<span class="c-mot">$1</span>');
  }
  const code = $('#code');
  const etapes = $$('.etapes-fenetre span');
  const faille = $('#note-faille');
  const ok = $('#note-ok');
  function ligne() {
    const s = document.createElement('span');
    s.className = 'ligne';
    code.appendChild(s);
    return s;
  }
  async function taper(texte) {
    const s = ligne();
    if (!calme) {
      for (let i = 1; i <= texte.length; i += 2) {
        s.textContent = texte.slice(0, i);
        const c = document.createElement('span');
        c.className = 'curseur';
        s.appendChild(c);
        await attendre(16);
      }
    }
    s.innerHTML = colorer(texte);
    return s;
  }
  const etape = (n) => etapes.forEach((e, i) => e.classList.toggle('faite', i < n));
  (async function jouer() {
    await attendre(1200);
    for (;;) {
      code.textContent = '';
      faille.classList.remove('visible');
      ok.classList.remove('visible');
      ok.hidden = true;
      faille.hidden = false;
      etape(0);
      const L = [];
      for (const l of scenario.vulnerable) L.push(await taper(l));
      etape(1);
      await attendre(600);
      L[scenario.ligne_fautive].classList.add('fautive');
      faille.classList.add('visible');
      etape(2);
      await attendre(2600);
      scenario.remplacees.forEach((i) => L[i].classList.add('barree'));
      await attendre(400);
      faille.classList.remove('visible');
      await attendre(300);
      faille.hidden = true;
      for (const l of scenario.correctif) (await taper(l)).classList.add('correcte');
      ok.hidden = false;
      await attendre(30);
      ok.classList.add('visible');
      etape(4);
      if (calme) return;
      await attendre(4500);
    }
  })();

  // Journal de correction : le projet du héros, rejoué. Aucun nom, aucune note inventée.
  const journal = $('#journal');
  const evts = [
    ['Rendu reçu', scenario.fichier, ''],
    ['Tests : 2 sur 3', 'injection SQL détectée', 'ko'],
    ['Correctif poussé', 'requête paramétrée', ''],
    ['Tests : 3 sur 3', 'pytest', 'ok'],
    ['Copie relue', 'grille détaillée', 'ok'],
  ];
  let ie = 0;
  function evenement() {
    const [a, b, c] = evts[ie++ % evts.length];
    const d = document.createElement('div');
    d.className = `entree ${c}`;
    const g = document.createElement('b');
    g.textContent = a;
    const dr = document.createElement('span');
    dr.style.color = '#6b7590';
    dr.textContent = b;
    d.append(g, dr);
    journal.prepend(d);
    while (journal.children.length > 4) journal.lastChild.remove();
  }
  for (let i = 0; i < (calme ? 4 : 2); i++) evenement();
  if (!calme) setInterval(evenement, 2200);

  // Notifications qui tournent.
  const alertes = $('#alertes');
  if (!calme) {
    setInterval(() => {
      const a = alertes.firstElementChild;
      a.style.opacity = 0;
      a.style.transform = 'translateY(-10px)';
      setTimeout(() => { a.style.opacity = ''; a.style.transform = ''; alertes.appendChild(a); }, 600);
    }, 3000);
  }

  // Projets en éventail : ils s'ouvrent quand on arrive dessus.
  new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('ouvert', calme || e.isIntersecting)), { threshold: 0.45 }).observe($('#projets'));

  // Cartes des portes : inclinaison légère à la souris.
  if (!calme) {
    $$('.cartes .carte', racine).forEach((c) => {
      c.addEventListener('pointermove', (e) => {
        const b = c.getBoundingClientRect();
        const x = (e.clientX - b.left) / b.width - 0.5;
        const y = (e.clientY - b.top) / b.height - 0.5;
        c.style.transform = `perspective(900px) rotateY(${x * 8}deg) rotateX(${-y * 8}deg) translateY(-6px)`;
      });
      c.addEventListener('pointerleave', () => { c.style.transform = ''; });
    });
  }

  // Réseau de points dans le héros, qui fuit la souris. Absent sous mouvement réduit, et en pause
  // quand le héros sort de l'écran.
  const heros = $('.heros', racine);
  if (!calme) {
    const cv = document.createElement('canvas');
    cv.id = 'reseau';
    cv.setAttribute('aria-hidden', 'true');
    heros.prepend(cv);
    const cx = cv.getContext('2d');
    let pts = [];
    let souris = { x: -999, y: -999 };
    const taille = () => {
      cv.width = heros.clientWidth;
      cv.height = heros.clientHeight;
      pts = Array.from({ length: Math.round(cv.width / 22) }, () => ({
        x: Math.random() * cv.width, y: Math.random() * cv.height,
        vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35,
      }));
    };
    taille();
    addEventListener('resize', taille);
    heros.addEventListener('pointermove', (e) => {
      const b = heros.getBoundingClientRect();
      souris = { x: e.clientX - b.left, y: e.clientY - b.top };
    });
    heros.addEventListener('pointerleave', () => { souris = { x: -999, y: -999 }; });
    let visible = true;
    new IntersectionObserver((es) => { visible = es[0].isIntersecting; }).observe(heros);
    (function dessiner() {
      if (visible) {
        cx.clearRect(0, 0, cv.width, cv.height);
        for (const p of pts) {
          const dx = p.x - souris.x;
          const dy = p.y - souris.y;
          const d = Math.hypot(dx, dy);
          if (d < 120 && d > 0) { p.x += (dx / d) * 1.6; p.y += (dy / d) * 1.6; }
          p.x += p.vx;
          p.y += p.vy;
          if (p.x < 0 || p.x > cv.width) p.vx *= -1;
          if (p.y < 0 || p.y > cv.height) p.vy *= -1;
          cx.fillStyle = 'rgba(159,195,255,.8)';
          cx.beginPath();
          cx.arc(p.x, p.y, 1.6, 0, 7);
          cx.fill();
        }
        for (let i = 0; i < pts.length; i++) {
          for (let j = i + 1; j < pts.length; j++) {
            const a = pts[i];
            const b = pts[j];
            const d = Math.hypot(a.x - b.x, a.y - b.y);
            if (d < 110) {
              cx.strokeStyle = `rgba(120,170,255,${(1 - d / 110) * 0.35})`;
              cx.beginPath();
              cx.moveTo(a.x, a.y);
              cx.lineTo(b.x, b.y);
              cx.stroke();
            }
          }
        }
      }
      requestAnimationFrame(dessiner);
    })();
  }

  // Lueur qui suit la souris.
  $$('.audit, .appel, .tuile, .carte, .ecran', racine).forEach((z) => {
    z.classList.add('lueur');
    z.addEventListener('pointermove', (e) => {
      const b = z.getBoundingClientRect();
      z.style.setProperty('--mx', `${e.clientX - b.left}px`);
      z.style.setProperty('--my', `${e.clientY - b.top}px`);
    });
  });

  // Boutons aimantés.
  if (!calme) {
    $$('.bouton', racine).concat($$('.ol-nav-action')).forEach((b) => {
      b.classList.add('magnet');
      b.addEventListener('pointermove', (e) => {
        const r = b.getBoundingClientRect();
        b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.25}px, ${(e.clientY - r.top - r.height / 2) * 0.35}px)`;
      });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
  }

  // Pastilles : texte qui se décode à l'apparition.
  const signes = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789<>/{}#';
  const obsP = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    obsP.unobserve(e.target);
    if (calme) return;
    const el = e.target;
    const fin = el.textContent;
    let n = 0;
    const t = setInterval(() => {
      el.textContent = [...fin].map((c, i) => (i < n || c === ' ' ? c : signes[(Math.random() * signes.length) | 0])).join('');
      if (++n > fin.length) { clearInterval(t); el.textContent = fin; }
    }, 28);
  }), { threshold: 0.6 });
  $$('.pastille', racine).forEach((p) => obsP.observe(p));

  // Titres : trait qui se dessine ; tuiles : bord vivant.
  $$('.tete-section .grand', racine).forEach((h) => h.classList.add('trait-dessine'));
  $$('.bento .tuile', racine).forEach((t) => t.classList.add('bord-vivant'));

  // Étoiles dans l'appel final.
  const appel = $('.appel', racine);
  const et = document.createElement('div');
  et.className = 'etoiles';
  et.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < 40; i++) {
    const s = document.createElement('i');
    s.style.cssText = `left:${Math.random() * 100}%;top:${Math.random() * 100}%;animation-delay:${Math.random() * 3}s`;
    et.appendChild(s);
  }
  appel.prepend(et);

  // Scanner : les failles s'allument, puis passent au vert une à une ; la note remonte.
  const radar = $('.radar', racine);
  const failles = $$('#failles li');
  const note = $('#score');
  let enVue = false;
  let cycleLance = false;
  function monterNote(de, a, ms) {
    const t0 = performance.now();
    (function pas(t) {
      const k = Math.min(1, (t - t0) / ms);
      note.textContent = Math.round(de + (a - de) * k);
      if (k < 1) requestAnimationFrame(pas);
    })(t0);
  }
  async function cycle() {
    for (;;) {
      radar.classList.remove('sain');
      failles.forEach((li) => { li.className = ''; });
      note.textContent = 31;
      for (const li of failles) { await attendre(550); li.classList.add('trouvee'); }
      await attendre(900);
      if (calme) note.textContent = 96; else monterNote(31, 96, failles.length * 600);
      for (const li of failles) { await attendre(600); li.classList.replace('trouvee', 'corrigee'); }
      radar.classList.add('sain');
      if (calme) return;
      await attendre(4000);
      while (!enVue) await new Promise((r) => setTimeout(r, 500));
    }
  }
  new IntersectionObserver((es) => {
    enVue = es[0].isIntersecting;
    if (enVue && !cycleLance) { cycleLance = true; cycle(); }
  }, { threshold: 0.4 }).observe(radar);

  auDefilement();
})();
