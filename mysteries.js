/* Family mysteries on a person's Wheel card: the flash-card deck (A) and the yellow "?" chips on the facts (C).
   Halley's picks, 5 Dec 2026 (claude/decision-mysteries-on-wheel-cards-5dec.md). Built by the mysteries-on-cards chat.

   The page calls FFMysteries.mount(dossierBox, pid, DECK, { open: fn(pid) }) after it draws a person's card.
   DECK comes from tools/mysteries/wheel_deck.py: { owner, endpoint, help, order: [pid…], cards: { pid: [card…] } }.
   One question per card. Front: the kind, "Card 1 of 2", the question, what we know, up to two records, then
   Next card and "I know this". "I know this" flips the card; the back is the answer, a photo or paper, how you
   know, and your name, one step at a time. "I don't know" sends nothing. Nothing moves on by itself.
   Answers go to the site's Apps Script (Mysteries tab); photos go the way Share a photo sends them (Submissions). */
(function () {
  'use strict';
  var HOW = ['I remember it', 'A family story', 'I have a paper or photo', 'A gravestone or record', 'It is a guess'];   // same words as Code-mysteries.gs
  var PAPER = HOW[2], IDK = "I don't know";
  var MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var BRC = { harris: ['#B5532A', '#9C4422'], lunsford: ['#2A7F86', '#1F6A70'], ledford: ['#6B4E9B', '#5B3F8A'], gibson: ['#C29A2B', '#765A0C'] };   // edge, and words that pass contrast
  var FILE_MAX = 25 * 1024 * 1024, FILE_N = 3, FILE_OK = /^(image\/|application\/pdf$)/, FILE_EXT = /\.(jpe?g|png|gif|webp|heic|heif|tiff?|bmp|pdf)$/i;
  var MIME_EXT = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/gif': 'gif', 'image/webp': 'webp', 'image/heic': 'heic', 'image/heif': 'heif', 'image/tiff': 'tif', 'application/pdf': 'pdf' };
  var ICON_FLIP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v6h-6"/></svg>';
  var ICON_CLIP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.4 11.1l-9.2 9.2a6 6 0 0 1-8.5-8.5l9.2-9.2a4 4 0 0 1 5.7 5.7l-9.2 9.2a2 2 0 0 1-2.8-2.8l8.5-8.5"/></svg>';
  var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var reduce = function () { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var thanked = {}; try { thanked = JSON.parse(store('ff-mysteries-thanked') || '{}') || {}; } catch (e) { thanked = {}; }
  var ST = {}, linkUsed = false, revealNext = '', revealFor = '', revealUntil = 0;

  // ---------------------------------------------------------------- mount
  function mount(box, pid, D, opts) {
    var cards = (D && D.cards && D.cards[pid]) || [];
    if (!box || !cards.length) return;
    var s = ST[pid] || (ST[pid] = { i: 0, side: 'front', step: 1, drafts: {}, files: {}, sent: '' });
    var q = new URLSearchParams(location.search), want = q.get('m'), jump = false;
    if (want && !linkUsed && (q.get('person') || '').toUpperCase() === pid) {
      linkUsed = true; var j = cards.map(function (c) { return c.id; }).indexOf(want);
      if (j >= 0) { s.i = j; s.side = 'front'; s.step = 1; jump = true; }
    }
    if (revealNext === pid) { revealNext = ''; jump = true; }
    if (jump) { revealFor = pid; revealUntil = Date.now() + 2500; }   // the Wheel may draw the card again straight after; keep the deck in view
    else if (revealFor === pid && Date.now() < revealUntil) jump = true;
    if (s.i >= cards.length) s.i = 0;
    var old = box.querySelector('#dossier-mysteries'); if (old) old.remove();
    var F = findFacts(box);
    var sec = document.createElement('section');
    sec.className = 'mys'; sec.id = 'dossier-mysteries'; sec.setAttribute('aria-labelledby', 'mys-h');
    sec.innerHTML = '<div class="mys-head"><h3 id="mys-h">Family mysteries (' + cards.length + ')</h3><span>Can you help?</span></div>' +
      '<div class="mys-stack' + (cards.length > 1 ? ' more' : '') + '"><article class="mys-card" aria-labelledby="mys-q"></article></div>' +
      '<p class="mys-mail">Trouble sending? Email <b>' + esc(D.help || '').replace('@', '@<wbr>') + '</b></p>';
    if (F.box) F.box.after(sec);
    else if (F.family) F.family.before(sec);
    else (box.firstElementChild || box).appendChild(sec);
    var X = { box: box, pid: pid, D: D, opts: opts || {}, cards: cards, s: s, sec: sec, card: sec.querySelector('.mys-card') };
    draw(X);
    chips(X, F);
    if (jump) { if (X.opts.show) X.opts.show(); requestAnimationFrame(function () { reveal(X, true); X.card.classList.add('lit'); }); }
  }

  // The facts box (Born / Died / Burial) and the Family block, as the Wheel draws them
  function labelEl(box, words) {
    var all = box.querySelectorAll('span.uppercase, span[class*="uppercase"]');
    for (var i = 0; i < all.length; i++) if (all[i].textContent.trim() === words) return all[i];
    return null;
  }
  function findFacts(box) {
    var F = { rows: {} };
    ['Born', 'Died', 'Burial', 'Emigration', 'Occupation'].forEach(function (w) {
      var l = labelEl(box, w); if (!l) return;
      F.rows[w.toLowerCase()] = l.parentElement;
      if (!F.box) F.box = l.parentElement.parentElement;
    });
    var fam = labelEl(box, 'Father') || labelEl(box, 'Mother');
    F.family = fam ? fam.closest('.border-t') : null;
    F.father = labelEl(box, 'Father'); F.mother = labelEl(box, 'Mother');
    return F;
  }
  // A fact row the Wheel didn't draw (no death date known, say), made like its own rows
  function addRow(X, F, key) {
    var words = key === 'born' ? 'Born' : 'Died';
    var like = F.box && F.box.firstElementChild;
    if (!F.box) {
      F.box = document.createElement('div');
      F.box.className = 'rounded-lg border border-hairline bg-parchment/50 divide-y divide-hairline/70';
      F.box.style.cssText = 'border:1px solid #E2DDD3;border-radius:8px;background:rgba(250,248,244,.5)';
      X.sec.before(F.box);
    }
    var row = document.createElement('div');
    row.className = like ? like.className : 'px-3.5 py-2 flex flex-col gap-0.5';
    if (!like) row.style.cssText = 'padding:8px 14px;display:flex;flex-direction:column;gap:2px';
    row.innerHTML = '<span class="text-[10px] uppercase tracking-wider font-semibold text-muted w-20 shrink-0">' + words + '</span><span class="text-xs text-ink leading-relaxed mys-added">Not known</span>';
    if (key === 'born' || !F.rows.born) F.box.insertBefore(row, F.box.firstChild); else F.rows.born.after(row);
    F.rows[key] = row; return row;
  }
  function chips(X, F) {
    var done = {};
    X.cards.forEach(function (c, i) {
      Object.keys(c.chips || {}).forEach(function (k) {
        var label = c.chips[k], b = document.createElement('button');
        b.type = 'button'; b.className = 'mys-chip';
        b.innerHTML = '<span class="q" aria-hidden="true">?</span>' + esc(label);
        b.setAttribute('aria-label', label + ' A family mystery: ' + c.q);
        b.addEventListener('click', function () { X.s.i = i; X.s.side = 'front'; X.s.step = 1; draw(X); reveal(X, true); X.card.classList.remove('lit'); void X.card.offsetWidth; X.card.classList.add('lit'); });
        if (k === 'born' || k === 'died') {
          var row = F.rows[k] || addRow(X, F, k), val = row.children[1] || row;
          var holder = val.querySelector('.mys-chiprow');
          if (!holder) { holder = document.createElement('span'); holder.className = 'mys-chiprow'; val.appendChild(holder); }
          holder.appendChild(b);
        } else if ((k === 'father' && F.father) || (k === 'mother' && F.mother)) {
          var line = (k === 'father' ? F.father : F.mother).parentElement, key = k + '-holder', h = done[key];
          if (!h) { h = document.createElement('div'); h.className = 'mys-chipline'; line.after(h); done[key] = h; }
          h.appendChild(b);
        }
      });
    });
  }

  // Bring the deck into view inside the scrolling card, and put the reader on the question
  function reveal(X, focus, tries) {
    // Tailwind's styles can land a moment after the page script; until the card panel scrolls, try again shortly
    if (X.box.scrollHeight <= X.box.clientHeight + 1 && (tries || 0) < 25) { setTimeout(function () { if (X.sec.isConnected) reveal(X, focus, (tries || 0) + 1); }, 100); return; }
    // offsets, not screen positions: Bigger text zooms the page, and offsets stay in the units scrollTop uses
    var sc = X.box, P = sc.offsetParent, off = function (el) { var y = 0; while (el && el !== P) { y += el.offsetTop; el = el.offsetParent; } return y; };
    var top = off(X.sec) - off(sc) - 8;
    if (sc.scrollTo) sc.scrollTo({ top: top, behavior: reduce() ? 'auto' : 'smooth' }); else sc.scrollTop = top;
    if (focus) { var h = X.card.querySelector('#mys-q'); if (h) h.focus({ preventScroll: true }); }
  }
  function keepTopInView(X) {
    var sc = X.box, r = X.card.getBoundingClientRect(), b = sc.getBoundingClientRect();
    if (r.top < b.top + 4 || r.top > b.bottom - 120) reveal(X, false);
  }

  // ---------------------------------------------------------------- drawing
  function draw(X, anim) {
    var c = X.cards[X.s.i], card = X.card, col = c.bs ? ['#351f38', '#351f38'] : (BRC[c.b] || ['#351f38', '#351f38']);
    card.style.setProperty('--c', col[0]); card.style.setProperty('--kc', col[1]);
    card.className = 'mys-card' + (X.s.side === 'back' ? ' mys-back' : '');
    card.innerHTML = X.s.side === 'back' ? backHTML(X, c) : frontHTML(X, c);
    card.dataset.id = c.id;
    if (X.s.side === 'back') wireBack(X, c); else wireFront(X, c);
    if (anim) { void card.offsetWidth; card.classList.add(anim); }
  }
  function lastCard(X) { return X.s.i >= X.cards.length - 1; }
  function nextPid(X) {
    var o = (X.D.order || []).filter(function (p) { return p !== X.pid && (X.D.cards[p] || []).length; }); if (!o.length) return '';
    var all = X.D.order, at = all.indexOf(X.pid);
    for (var k = 1; k <= all.length; k++) { var p = all[(at + k) % all.length]; if (p !== X.pid && (X.D.cards[p] || []).length) return p; }
    return '';
  }

  function tileLab(d) { return d.tag ? '<b>' + esc(d.tag.charAt(0)) + '</b> <span>' + esc(cap(d.tag.slice(3))) + '</span>' : '<span>' + esc(d.t) + '</span>'; }
  // Picture addresses: the site's own picture folder (IMG_DIR on the Wheel) in front of the file name
  function pic(X, d) { return (X.opts.imgDir || '') + d.f; }
  function cap(t) { t = String(t || ''); return t.charAt(0).toUpperCase() + t.slice(1); }
  function frontHTML(X, c) {
    var n = X.cards.length, th = thanked[c.id], docs = (c.docs || []).slice(0, 2);
    var h = '<div class="mys-tab"><span class="mys-kind">' + esc(c.kind) + '</span><span class="mys-n" aria-live="polite">Card ' + (X.s.i + 1) + ' of ' + n + '</span></div>' +
      '<h4 class="mys-q" id="mys-q" tabindex="-1">' + esc(c.q) + '</h4><p class="mys-known">' + esc(c.known) + '</p>';
    if (docs.length) {
      h += '<div class="mys-tiles ' + (docs.length === 1 ? 'one' : 'two') + '">' + docs.map(function (d, i) {
        return '<button type="button" class="mys-tile" data-doc="' + i + '"><img src="' + esc(pic(X, d)) + '" alt="" loading="lazy" decoding="async" /><span class="lab">' + tileLab(d) + '<span class="ff-sr-only">, look closer</span></span></button>';
      }).join('') + '</div>';
    } else if (c.share) {
      h += '<div class="mys-nopic"><span>Have one? Send a phone picture of it.</span></div>';
    }
    if (c.solved) h += '<div class="mys-stamp">Solved<small>thanks to ' + esc(c.solved.by) + '</small></div>';
    else if (th) h += '<div class="mys-stamp" id="mys-stamp">Thank you, ' + esc(th) + '<small>' + esc(X.D.owner || '') + ' will look at it</small></div>';
    var np = nextPid(X);
    h += '<div class="mys-acts">' +
      (!lastCard(X) ? '<button type="button" class="mys-btn" data-act="next">Next card</button>' : '') +
      '<button type="button" class="mys-btn know" data-act="know">' + (c.solved || th ? 'I know more' : 'I know this') + ' ' + ICON_FLIP + '</button>' +
      (lastCard(X) && np ? '<button type="button" class="mys-btn person" data-act="person">Next person with mysteries &rsaquo;</button>' : '') +
      '</div><div class="mys-foot"><button type="button" class="mys-quiet" data-act="ask">Ask someone in the family</button><span class="mys-n" role="status" data-said></span></div>';
    return h;
  }
  function wireFront(X, c) {
    var card = X.card;
    card.querySelectorAll('[data-doc]').forEach(function (t) { t.addEventListener('click', function () { view(X, c, +t.dataset.doc, t); }); });
    on(card, 'next', function () { go(X, 1); });
    on(card, 'know', function () { X.s.step = 1; flip(X, 'back'); });
    on(card, 'person', function () { person(X); });
    on(card, 'ask', function () { ask(X, c); });
  }
  function on(card, act, fn) { var b = card.querySelector('[data-act="' + act + '"]'); if (b) b.addEventListener('click', function () { if (b.getAttribute('aria-disabled') === 'true') return; fn(b); }); }

  // ---- the back: the answer, one step at a time
  function answerHTML(c) {
    var a = c.a, h = '';
    if (a.type === 'date') {
      h += '<div class="mys-dmy"><label>Day<select id="m-day"><option value="">Day</option>' + Array.from({ length: 31 }, function (_, i) { return '<option>' + (i + 1) + '</option>'; }).join('') + '</select></label>' +
        '<label>Month<select id="m-month"><option value="">Month</option>' + MN.map(function (m, i) { return '<option value="' + (i + 1) + '">' + m + '</option>'; }).join('') + '</select></label>' +
        '<label>Year<input type="number" inputmode="numeric" id="m-year" min="1500" max="2030" value="' + esc(a.year || '') + '" /></label></div>';
    } else if (a.type === 'choice') {
      h += '<div role="radiogroup" aria-labelledby="mys-q">' + a.choices.map(function (ch, i) {
        var val = ch.t === IDK ? IDK : ch.t + (ch.src ? ' (' + ch.src + ')' : '');
        return '<label class="mys-pick"><input type="radio" name="choice" value="' + esc(val) + '" /><span><span class="lt">' + 'ABCDEFG'[i] + '.</span> ' + esc(ch.t) +
          (ch.src ? '<small>' + esc(cap(ch.src)) + '</small>' : '') + '</span></label>';
      }).join('') + '</div>';
    } else {
      var lab = a.type === 'people' ? 'Names, left to right if it is a photo' : a.type === 'place' ? 'A town, a county, a farm: whatever you know' : 'Tell us what you know';
      h += '<label class="ff-sr-only" for="m-text">' + lab + '</label><textarea id="m-text" maxlength="2000" placeholder="' + esc(lab) + '"></textarea>';
    }
    return h;
  }
  function filesHTML(X, c) {
    var fs = X.s.files[c.id] || [];
    return '<input type="file" class="mys-file" id="m-file" multiple accept="image/*,application/pdf" tabindex="-1" aria-hidden="true" />' +
      '<button type="button" class="mys-add" data-act="add"' + (fs.length >= FILE_N ? ' aria-disabled="true"' : '') + '>' + ICON_CLIP +
      (fs.length ? (fs.length < FILE_N ? 'Add another photo or paper' : 'That is the most for one answer') : 'Add a photo or paper') + '</button>' +
      (fs.length ? '<div class="mys-files"><span aria-live="polite">' + esc(fs.length === 1 ? fs[0].name : fs.length + ' added') + '</span><button type="button" class="mys-quiet" data-act="rm">Remove</button></div>' : '') +
      '<span class="mys-err" id="m-file-err" role="alert" hidden></span>';
  }
  function backHTML(X, c) {
    var s = X.s, d = s.drafts[c.id] || {}, tot = (d['r:how'] === PAPER && !(s.files[c.id] || []).length) ? 4 : 3;
    var at = s.step === 2.5 ? 3 : s.step === 3 ? tot : s.step, h = '';
    h += '<div class="mys-tab"><button type="button" class="mys-chipbtn" data-act="flip">&lsaquo; ' + (s.step === 1 ? 'Flip back' : 'Back') + '</button>' +
      '<span class="mys-n" aria-live="polite">Your answer &middot; ' + at + ' of ' + tot + '</span></div><form novalidate>';
    if (s.step === 1) h += '<h4 class="mys-q" id="mys-q" tabindex="-1">' + esc(c.q) + '</h4><span class="mys-err" id="m-err" role="alert" hidden></span>' + answerHTML(c) + filesHTML(X, c);
    if (s.step === 2) h += '<h4 class="mys-q" id="mys-q" tabindex="-1">How do you know?</h4><span class="mys-err" id="m-err" role="alert" hidden></span><div class="mys-hows" role="radiogroup" aria-labelledby="mys-q">' +
      HOW.map(function (t) { return '<label class="mys-pick"><input type="radio" name="how" value="' + esc(t) + '" /><span>' + esc(t) + '</span></label>'; }).join('') + '</div>';
    if (s.step === 2.5) h += '<h4 class="mys-q" id="mys-q" tabindex="-1">Add the photo or paper</h4><p class="mys-help">A phone picture of it is fine (up to 3). No photo handy? Skip this step.</p>' + filesHTML(X, c);
    if (s.step === 3) h += '<h4 class="mys-q" id="mys-q" tabindex="-1">Who is answering?</h4><span class="mys-err" id="m-err" role="alert" hidden></span>' +
      '<label class="mys-lab" for="m-name">Your name</label><input type="text" id="m-name" maxlength="120" autocomplete="name" />' +
      '<label class="mys-lab" for="m-contact" style="margin-top:12px">Email or phone <span class="opt">(if you like)</span></label><input type="text" id="m-contact" maxlength="200" autocomplete="email" />' +
      '<div class="mys-trap" aria-hidden="true"><label>Leave this empty <input type="text" id="m-website" tabindex="-1" autocomplete="off" /></label></div>';
    h += '<div class="mys-acts"><button type="submit" class="mys-btn dark" data-act="go">' + primaryWords(X, c) + '</button></div></form>' +
      '<p class="mys-fail" id="m-fail" role="alert" hidden></p>';
    return h;
  }
  function primaryWords(X, c) {
    var s = X.s, d = s.drafts[c.id] || {};
    if (s.step === 1) return d['r:choice'] === IDK ? (lastCard(X) ? 'Skip this one' : 'Skip to the next card') : 'Next step';
    if (s.step === 2.5) return (s.files[c.id] || []).length ? 'Next step' : 'Skip this step';
    if (s.step === 3) return 'Send my answer';
    return 'Next step';
  }
  function wireBack(X, c) {
    var card = X.card, form = card.querySelector('form');
    restore(X, c);
    var nm = store('ff-mysteries-name'); if (nm && card.querySelector('#m-name') && !card.querySelector('#m-name').value) card.querySelector('#m-name').value = nm;
    form.addEventListener('input', function () { save(X, c); });
    form.addEventListener('change', function () { save(X, c); card.querySelector('[data-act="go"]').textContent = primaryWords(X, c); });
    form.addEventListener('submit', function (e) { e.preventDefault(); primary(X, c); });
    on(card, 'flip', function () { stepBack(X, c); });
    on(card, 'add', function () { card.querySelector('#m-file').click(); });
    on(card, 'rm', function () { delete X.s.files[c.id]; save(X, c); draw(X); var a = card.querySelector('[data-act="add"]'); if (a) a.focus(); });
    var fi = card.querySelector('#m-file');
    if (fi) fi.addEventListener('change', function () { var bad = addFiles(X, c, fi.files); save(X, c); draw(X); err(X, 'm-file-err', bad); var a = card.querySelector('[data-act="add"]'); if (a) a.focus(); });
  }
  function save(X, c) {
    var d = X.s.drafts[c.id] || {};
    X.card.querySelectorAll('form input, form select, form textarea').forEach(function (el) {
      if (el.type === 'file') return;
      if (el.type === 'radio') { if (el.checked) d['r:' + el.name] = el.value; } else if (el.id) d[el.id] = el.value;
    });
    X.s.drafts[c.id] = d;
  }
  function restore(X, c) {
    var d = X.s.drafts[c.id]; if (!d) return;
    Object.keys(d).forEach(function (k) {
      if (k.indexOf('r:') === 0) { var r = X.card.querySelector('input[name="' + k.slice(2) + '"][value="' + (window.CSS && CSS.escape ? CSS.escape(d[k]) : d[k]) + '"]'); if (r) r.checked = true; }
      else { var el = X.card.querySelector('#' + k); if (el) el.value = d[k]; }
    });
  }
  function radio(X, name) { var d = X.s.drafts[X.card.dataset.id] || {}; return d['r:' + name] || ''; }
  function err(X, id, text) { var e = X.card.querySelector('#' + id); if (!e) return; e.textContent = text || ''; e.hidden = !text; }
  function field(X, id) { return X.card.querySelector('#' + id); }

  function addFiles(X, c, list) {
    var have = X.s.files[c.id] || [], bad = '';
    Array.prototype.slice.call(list || []).forEach(function (f) {
      if (!FILE_OK.test(f.type) && !FILE_EXT.test(f.name)) { bad = 'Please choose a photo, a scan or a PDF.'; return; }
      if (f.size > FILE_MAX) { bad = 'That file is too large to send here. Try a smaller copy.'; return; }
      if (have.length >= FILE_N) { bad = 'Up to ' + FILE_N + ' can go with one answer. Share a photo takes more.'; return; }
      have.push(f);
    });
    if (have.length) X.s.files[c.id] = have;
    return bad;
  }

  function answerText(X, c) {
    var d = X.s.drafts[c.id] || {}, a = c.a;
    if (a.type === 'date') {
      var day = d['m-day'] || '', m = d['m-month'] || '', y = (d['m-year'] || '').trim();
      if (!day && !m) return { bad: 'Please choose at least a month.', at: 'm-month' };
      return { t: [day, m ? MN[m - 1] : '', y].filter(Boolean).join(' ') };
    }
    if (a.type === 'choice') return d['r:choice'] ? { t: d['r:choice'] } : { bad: 'Please pick one.', at: null };
    var t = (d['m-text'] || '').trim();
    return t ? { t: t } : { bad: 'Please write your answer first.', at: 'm-text' };
  }

  function primary(X, c) {
    var s = X.s; save(X, c); err(X, 'm-err', '');
    if (s.step === 1) {
      if (c.a.type === 'choice' && radio(X, 'choice') === IDK) { delete s.drafts[c.id]; delete s.files[c.id]; return lastCard(X) ? flip(X, 'front') : go(X, 1); }   // nothing is sent
      var a = answerText(X, c);
      if (a.bad) { err(X, 'm-err', a.bad); var f = a.at ? field(X, a.at) : X.card.querySelector('input[name=choice]'); if (f) f.focus(); return; }
      s.step = 2; return turn(X);
    }
    if (s.step === 2) {
      if (!radio(X, 'how')) { err(X, 'm-err', 'Please pick one. "It is a guess" is fine.'); X.card.querySelector('input[name=how]').focus(); return; }
      s.step = radio(X, 'how') === PAPER && !(s.files[c.id] || []).length ? 2.5 : 3; return turn(X);
    }
    if (s.step === 2.5) { s.step = 3; return turn(X); }
    send(X, c);
  }
  function stepBack(X, c) {
    var s = X.s; save(X, c);
    if (s.step === 1) return flip(X, 'front');
    s.step = s.step === 3 ? (radio(X, 'how') === PAPER && !(s.files[c.id] || []).length ? 2.5 : 2) : s.step === 2.5 ? 2 : 1;
    turn(X);
  }
  // A new step on the back: the card stays put, the words change, the reader lands on the step's question
  function turn(X) { draw(X); keepTopInView(X); focusStep(X); }
  function focusStep(X) {
    var f = X.card.querySelector('form select, form input:not([type=hidden]):not([type=file]):not([tabindex="-1"]), form textarea');
    var h = X.card.querySelector('#mys-q');
    (X.s.step === 3 && f ? f : h || f).focus({ preventScroll: true });
  }

  function flip(X, side) {
    var card = X.card, done = function () {
      X.s.side = side; if (side === 'front') X.s.step = 1;
      draw(X, reduce() ? '' : 'flip-in'); keepTopInView(X);
      if (side === 'back') focusStep(X); else { var h = card.querySelector('#mys-q'); if (h) h.focus({ preventScroll: true }); }
    };
    if (reduce()) return done();
    card.classList.add('flip-out'); setTimeout(done, 130);
  }
  function go(X, step) {
    var n = X.s.i + step; if (n < 0 || n >= X.cards.length) return;
    if (X.s.side === 'back') save(X, X.cards[X.s.i]);
    X.s.i = n; X.s.side = 'front'; X.s.step = 1;
    draw(X, reduce() ? '' : 'slide'); keepTopInView(X);
    var h = X.card.querySelector('#mys-q'); if (h) h.focus({ preventScroll: true });
  }
  function person(X) {
    var p = nextPid(X); if (!p || !X.opts.open) return;
    if (ST[p]) { ST[p].i = 0; ST[p].side = 'front'; ST[p].step = 1; }
    revealNext = p;
    if (!X.opts.open(p)) revealNext = '';
  }

  // ---- sending: the answer first, then any photos, the way Share a photo sends them
  function send(X, c) {
    var s = X.s, d = s.drafts[c.id] || {}, name = (d['m-name'] || '').trim(), contact = d['m-contact'] || '', trap = d['m-website'] || '';
    var how = radio(X, 'how'), a = answerText(X, c);
    if (!name) { err(X, 'm-err', 'Please add your name.'); field(X, 'm-name').focus(); return; }
    store('ff-mysteries-name', name);
    var btn = X.card.querySelector('[data-act="go"]'), fail = X.card.querySelector('#m-fail');
    fail.hidden = true; btn.setAttribute('aria-disabled', 'true'); btn.disabled = true; btn.textContent = 'Sending…';
    var fs = (s.files[c.id] || []).slice(), answered = s.sent === c.id;
    var withFiles = fs.length ? '\n[With ' + fs.length + (fs.length === 1 ? ' photo or paper' : ' photos or papers') + ': in the Submissions tab]' : '';
    (answered ? Promise.resolve({ ok: true }) : fetch(X.D.endpoint, {
      method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({ kind: 'mystery', id: c.id, mysteryKind: c.kind, person: c.name + ' [' + c.pid + ']', question: c.q,
        answer: a.t + withFiles, how: how, guess: how === 'It is a guess', name: name, contact: contact, website: trap })
    }).then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); })).then(function (out) {
      if (!out || out.ok !== true) { var e = new Error('refused'); e.why = out && out.error; throw e; }
      s.sent = c.id;
      return sendFiles(X, c, fs, name, contact, trap, btn).catch(function (e) { e.photo = true; throw e; });
    }).then(function () {
      thanked[c.id] = name.split(/\s+/)[0]; store('ff-mysteries-thanked', JSON.stringify(thanked));
      delete s.drafts[c.id]; delete s.files[c.id]; s.sent = '';
      s.side = 'front'; s.step = 1; draw(X, reduce() ? '' : 'flip-in'); keepTopInView(X);
      var st = X.card.querySelector('#mys-stamp'); if (st) st.classList.add('thump');
      var k = X.card.querySelector('[data-act="next"], [data-act="person"]') || X.card.querySelector('#mys-q'); if (k) k.focus({ preventScroll: true });
    }).catch(function (e) {
      btn.disabled = false; btn.setAttribute('aria-disabled', 'false');
      if (e.photo) {
        if (e.sent) s.files[c.id] = fs.slice(e.sent);
        btn.textContent = 'Send the photo again';
        fail.textContent = e.why === 'size' ? 'Your answer arrived, but that photo is too large to send here. Press Back to remove it, then try a smaller copy or use Share a photo.' :
          e.why === 'type' ? 'Your answer arrived, but that kind of file cannot be sent. Please choose a photo, a scan or a PDF.' :
          'Your answer arrived, thank you. The photo did not go through. Check your connection and press Send the photo again, or send it later with Share a photo.';
      } else {
        btn.textContent = 'Send my answer';
        fail.textContent = e.why === 'busy' ? 'A lot has been sent today. Please try again tomorrow.' :
          'That did not go through. Everything you typed is still here. Please check your connection and press Send my answer again, or email your answer to ' + (X.D.help || 'the address below') + '.';
      }
      fail.hidden = false;
    });
  }
  function fileName(f) { return FILE_EXT.test(f.name) ? f.name : (f.name || 'photo') + '.' + (MIME_EXT[f.type] || 'jpg'); }
  function toBase64(file) {
    return new Promise(function (resolve, reject) {
      var r = new FileReader();
      r.onload = function () { var t = String(r.result); resolve(t.slice(t.indexOf(',') + 1)); };
      r.onerror = function () { reject(new Error('read')); };
      r.readAsDataURL(file);
    });
  }
  function sendFiles(X, c, fs, name, contact, trap, btn) {
    var i = 0;
    function next() {
      if (i >= fs.length) return Promise.resolve();
      var f = fs[i];
      btn.textContent = fs.length > 1 ? 'Sending ' + (i + 1) + ' of ' + fs.length + '…' : 'Sending the photo…';
      return toBase64(f).then(function (data) {
        return fetch(X.D.endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
          body: JSON.stringify({ fileName: fileName(f), data: data, who: c.name + ' [On the Wheel: ' + c.name + ' ' + c.pid + ']', when: '', where: '',
            note: '[Sent with a family mystery answer: ' + c.q + ' (' + c.id + ')]' + (fs.length > 1 ? '\n[Sent together: ' + (i + 1) + ' of ' + fs.length + ']' : ''),
            living: '', name: name, contact: contact, okToShow: false, website: trap }) });
      }).then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); }).then(function (out) {
        if (!out || out.ok !== true) { var e = new Error('refused'); e.why = out && out.error; throw e; }
        i++; return next();
      });
    }
    return next().catch(function (e) { e.sent = i; throw e; });
  }

  // ---- Ask someone: the phone's share sheet, or the link copied
  function ask(X, c) {
    var url = location.origin + location.pathname + '?person=' + encodeURIComponent(X.pid) + '&m=' + encodeURIComponent(c.id);
    var text = 'Can you help solve a family mystery? ' + c.q, said = X.card.querySelector('[data-said]');
    if (navigator.share) { navigator.share({ title: 'A family mystery', text: text, url: url }).catch(function () {}); return; }
    var ok = function () { said.textContent = 'Link copied. Paste it into a message.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text + ' ' + url).then(ok, function () { window.prompt('Copy this link', url); });
    else window.prompt('Copy this link', url);
  }

  // ---- A picture opened whole, over everything, with Back top left
  function view(X, c, i, from) {
    var docs = (c.docs || []).slice(0, 2), d = docs[i]; if (!d) return;
    var v = document.createElement('div');
    v.className = 'mys-view'; v.setAttribute('role', 'dialog'); v.setAttribute('aria-modal', 'true'); v.setAttribute('aria-label', d.t);
    v.innerHTML = '<div class="top"><button type="button" class="mys-chipbtn">&lsaquo; Back</button><span>' + esc(d.t) + (d.k ? ' &middot; ' + esc(d.k) : '') + '</span></div>' +
      '<div class="pic"><img src="' + esc(pic(X, d)) + '" alt="' + esc(d.t) + '" /></div>';
    document.body.appendChild(v);
    var close = function () { v.remove(); document.removeEventListener('keydown', key, true); if (from) from.focus(); };
    var key = function (e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } };
    document.addEventListener('keydown', key, true);
    v.querySelector('button').addEventListener('click', close);
    v.querySelector('button').focus();
  }

  window.FFMysteries = { mount: mount };
})();
