// ════════════ НАСТОЯЩИЕ АККАУНТЫ: вход через GitHub, рейтинг, чат ════════════
// Если сервер с базой не настроен, Verix продолжает работать в браузерном режиме.
(function () {
  'use strict';
  let ME = null;         // { user, profile, skills, rep, place }
  let chatWith = null;   // { uid, name }
  let pollTimer = null;

  async function getJSON(url) {
    try { const r = await fetch(url, { credentials: 'same-origin', headers: { Accept: 'application/json' } }); return r.ok ? await r.json() : null; }
    catch (e) { return null; }
  }
  async function postJSON(url, body) {
    const r = await fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || 'Ошибка сервера');
    return data;
  }
  const loggedIn = () => !!(ME && ME.user);
  window.vxAccount = () => ME;

  // ── вход и синхронизация ──
  window.vxGithubLogin = function () { location.href = '/api/auth/login'; };

  function mergeServer(data) {
    const p = loadP(), sp = data.profile || {};
    const tags = Array.isArray(sp.tags) ? sp.tags : [];
    if (sp.name && sp.name !== 'Ученик') Object.assign(p, {
      name: sp.name, grade: sp.grade || p.grade, city: sp.city || p.city, goal: sp.goal || p.goal,
      tag1: tags[0] || '', tag2: tags[1] || '', tag3: tags[2] || '', onboarded: p.onboarded || Date.now(),
    });
    p.public = sp.public !== false; p.dm = sp.dm !== false; if (data.user.login) p.github = 'https://github.com/' + data.user.login;
    if ((!sp.name || sp.name === 'Ученик') && (!p.name || p.name === 'Ученик')) p.name = data.user.name || data.user.login;
    saveP(p);
    // навыки с сервера (только свои репозитории) — главный источник правды
    const server = (data.skills || []).map((s) => ({ skill: s.skill, score: s.score, level: s.level, source: 'github', repo: s.repo, date: s.at, owner: s.ownership }));
    const local = store.get('skills', []).filter((x) => !server.some((y) => y.skill === x.skill && (y.repo || '').toLowerCase() === (x.repo || '').toLowerCase()));
    store.set('skills', [...server, ...local].slice(0, 30));
  }

  async function syncProfile() {
    if (!loggedIn()) return;
    const p = loadP();
    if (!p.onboarded || !p.name || p.name === 'Ученик') return; // имя по умолчанию на сервер не отправляем
    try {
      await postJSON('/api/profile', { name: p.name, grade: p.grade, city: p.city, tags: [p.tag1, p.tag2, p.tag3].filter(Boolean), goal: p.goal || '', public: p.public !== false, dm: p.dm !== false });
      await refreshMe();
    } catch (e) { toast('Не получилось сохранить на сервере: ' + e.message); }
  }
  window.vxSyncProfile = syncProfile;

  async function refreshMe() {
    const data = await getJSON('/api/me');
    if (data && data.user) { ME = data; mergeServer(data); }
    if (window.renderProfile) { renderProfile(); renderSavedSkills(); }
    renderRankings();
    return data;
  }

  // Результат SkillProof: сохранился ли навык в аккаунте
  window.vxProofNote = function (proof) {
    if (!proof) return;
    if (proof.recorded) { toast(proof.ownership === 'owner' ? 'Навык сохранён в аккаунте: это твой репозиторий' : 'Навык сохранён в аккаунте: ты соавтор репозитория'); refreshMe(); }
    else if (proof.ownership === 'not_yours') toast('Это не твой репозиторий — в рейтинг он не попадёт');
    else if (proof.ownership === 'no_github') toast('Навык сохранён в профиле. Чтобы он попал в рейтинг, войди через GitHub: так видно, что репозиторий твой.');
  };

  // ── рейтинг ──
  async function renderRankings() {
    const box = document.getElementById('rankList'), mine = document.getElementById('myRankCard');
    if (!box) return;
    const data = await getJSON('/api/rank');
    if (!data || !Array.isArray(data.list)) return; // сервер не настроен — остаётся пояснение
    document.getElementById('rankHint').hidden = true;
    const T = (x) => (window.vxT ? vxT(x) : x);
    const row = (r) => `
      <div class="proj rank-row${r.me ? ' rank-me' : ''}">
        <div class="rank-place">${esc(r.place)}</div>
        <div class="proj-name rank-name">${r.me ? esc(T('Ты')) + ' · ' : ''}${esc(r.name)}</div>
        <div class="proj-score">${esc(r.score)}</div>
        ${loggedIn() && !r.me && r.dm ? `<button type="button" class="nbtn rank-msg" data-uid="${esc(r.uid)}" data-name="${esc(r.name)}" onclick="vxOpenChat(this.dataset.uid,this.dataset.name)" aria-label="Написать">✉</button>` : ''}
      </div>`;
    box.innerHTML = data.list.length ? data.list.map(row).join('') : `<div class="hint">${esc('Пока в рейтинге никого нет — стань первым: войди через GitHub и проверь свой проект.')}</div>`;
    if (mine && loggedIn()) {
      // как в таблице лидеров: ты и соседи сверху и снизу
      if (data.around && data.around.length) mine.innerHTML = `<div class="rank-list">${data.around.map(row).join('')}</div><div class="hint" style="margin-top:8px">${esc(T('Всего в рейтинге'))}: ${esc(data.total)} · ${esc('Скор по коду из своих репозиториев')}</div>`;
      else if (ME.rep && loadP().public === false) mine.innerHTML = `<div class="hint">${esc('Ты скрыт из рейтинга. Включить: Профиль → Редактировать → «Показывать меня в рейтинге».')}</div>`;
      else mine.innerHTML = `<div class="hint">${esc('Проверь в SkillProof свой репозиторий — и ты появишься в рейтинге.')}</div>`;
    } else if (mine && !loggedIn()) {
      if (!mine.querySelector('.gh-btn')) mine.insertAdjacentHTML('beforeend', `<button class="go-btn gh-btn" style="margin-top:10px" onclick="vxGithubLogin()">${esc('Войти через GitHub')}</button>`);
    }
    const ac = document.getElementById('adminCard'); if (ac) ac.hidden = !(ME && ME.user && ME.user.admin);
    const tc = document.getElementById('teacherCard'); if (tc) tc.hidden = !(ME && ME.user && ME.user.teacher);
    renderClassCard();
    if (window.a11yRefresh) a11yRefresh(box);
  }
  window.vxRenderRankings = renderRankings;

  // ── чат ──
  function shell(title, body) {
    document.getElementById('modal-content').innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;"><h2 style="font-family:var(--display);font-size:17px;">${esc(title)}</h2><button class="nbtn" onclick="vxCloseChat()" aria-label="Закрыть">×</button></div>${body}`;
    document.getElementById('modal-overlay').classList.add('show');
  }
  window.vxCloseChat = function () { clearInterval(pollTimer); pollTimer = null; chatWith = null; replyTo = null; closeModal(); };

  window.vxOpenInbox = async function () {
    if (!loggedIn()) { toast('Войди через GitHub, чтобы писать ученикам'); return; }
    shell('Сообщения', `<div class="hint">${esc('Загружаем…')}</div>`);
    try {
      const { threads } = await postJSON('/api/chat', { action: 'threads' });
      shell('Сообщения', threads.length ? `<div style="display:flex;flex-direction:column;gap:7px;">${threads.map((t) => `<button type="button" class="proj" data-uid="${esc(t.uid)}" data-name="${esc(t.name)}" onclick="vxOpenChat(this.dataset.uid,this.dataset.name)" style="text-align:left"><div class="proj-name" style="flex:1">${esc(t.name)}</div>${t.unread ? `<span class="badge thread-badge">${esc(t.unread)}</span>` : ''}</button>`).join('')}</div>`
        : `<div class="hint">${esc('Пока нет переписок. Напиши ученику из рейтинга — кнопка ✉ рядом с его баллом.')}</div>`);
    } catch (e) { shell('Сообщения', `<div class="hint">${esc(e.message)}</div>`); }
  };

  // ── сообщения: ответ, пересылка, удаление, перевод (как в мессенджерах) ──
  let lastRender = '', replyTo = null, msgs = [];
  const trans = {};          // id → { text, lang, show }
  const T = (s) => (window.vxT ? vxT(s) : s);
  const hhmm = (at) => new Date(at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  function bubble(m) {
    if (m.deleted) return `<div class="msg msg-del${m.mine ? ' msg-mine' : ''}" data-id="${esc(m.id)}"><div class="msg-t">🚫 ${esc(T('Сообщение удалено'))}</div><div class="msg-at">${esc(hhmm(m.at))}</div></div>`;
    const tr = trans[m.id];
    const body = tr && tr.show
      ? `<div class="msg-t">${esc(tr.text)}</div><button type="button" class="msg-tr" data-act="orig" data-id="${esc(m.id)}">${esc(T('Перевод · показать оригинал'))}</button>`
      : `<div class="msg-t">${esc(m.text)}</div>`;
    const who = (mine) => (mine ? T('Ты') : chatWith.name);
    return `<div class="msg${m.mine ? ' msg-mine' : ''}" data-id="${esc(m.id)}" tabindex="0" role="button" aria-haspopup="menu" aria-label="${esc(T('Действия с сообщением'))}">`
      + (m.fwd ? `<div class="msg-fwd">↪ ${esc(T('Переслано от'))} ${esc(m.fwd.name)}</div>` : '')
      + (m.reply ? `<div class="msg-reply" data-act="jump" data-id="${esc(m.reply.id)}"><b>${esc(who(m.reply.mine))}</b><span>${esc(m.reply.text || T('Сообщение удалено'))}</span></div>` : '')
      + `${body}<div class="msg-at">${esc(hhmm(m.at))}</div></div>`;
  }

  async function loadMessages(force) {
    if (!chatWith) return;
    try {
      const { messages } = await postJSON('/api/chat', { action: 'messages', with: chatWith.uid });
      const box = document.getElementById('chatBox'); if (!box) return;
      msgs = messages;
      if (window.vxRefreshUnread && force) vxRefreshUnread();
      const html = messages.length ? messages.map(bubble).join('') : `<div class="hint">${esc(T('Начни разговор: расскажи о своём проекте или предложи сделать что-то вместе.'))}</div>`;
      if (!force && html === lastRender) return; // ничего не изменилось — не сбиваем меню и прокрутку
      const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
      closeMenu();
      box.innerHTML = html; lastRender = html;
      if (atBottom || force === 'bottom') box.scrollTop = box.scrollHeight;
    } catch (e) { /* временная ошибка сети — попробуем при следующем опросе */ }
  }
  function rerender() {
    const box = document.getElementById('chatBox'); if (!box) return;
    const top = box.scrollTop; box.innerHTML = lastRender = msgs.map(bubble).join(''); box.scrollTop = top;
  }

  function closeMenu() { const m = document.getElementById('msgMenu'); if (m) m.remove(); }
  function openMenu(id, el) {
    closeMenu();
    const m = msgs.find((x) => x.id === id); if (!m || m.deleted) return;
    const items = [['reply', '↩ ' + T('Ответить')], ['forward', '↪ ' + T('Переслать')], ['translate', '🌐 ' + T('Перевести')], ['copy', '⧉ ' + T('Копировать')], ['del_me', '🗑 ' + T('Удалить у меня')]];
    if (m.mine) items.push(['del_all', '🗑 ' + T('Удалить у всех')]);
    const menu = document.createElement('div');
    menu.id = 'msgMenu'; menu.className = 'msg-menu'; menu.setAttribute('role', 'menu');
    menu.innerHTML = items.map(([a, l]) => `<button type="button" role="menuitem" data-act="${a}"${a.startsWith('del') ? ' class="danger"' : ''}>${esc(l)}</button>`).join('');
    const wrap = document.getElementById('chatWrap'); wrap.appendChild(menu);
    const r = el.getBoundingClientRect(), w = wrap.getBoundingClientRect();
    menu.style.top = Math.max(4, Math.min(r.bottom - w.top + 4, w.height - menu.offsetHeight - 4)) + 'px';
    menu.style[m.mine ? 'right' : 'left'] = '8px';
    menu.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { closeMenu(); doAction(b.dataset.act, m); } });
    menu.querySelector('button').focus();
  }

  async function doAction(act, m) {
    try {
      if (act === 'reply') { replyTo = m; showReplyBar(); document.getElementById('chatText').focus(); }
      else if (act === 'copy') { await navigator.clipboard.writeText(m.text); toast(T('Скопировано')); }
      else if (act === 'translate') {
        const lang = window.vxLang ? vxLang() : 'ru';
        if (!trans[m.id] || trans[m.id].lang !== lang) {
          toast(T('Переводим…'));
          const r = await postJSON('/api/chat', { action: 'translate', with: chatWith.uid, id: m.id, lang });
          trans[m.id] = { text: r.text, lang, show: true };
        } else trans[m.id].show = true;
        rerender();
      } else if (act === 'del_me' || act === 'del_all') {
        const all = act === 'del_all';
        if (!confirm(T(all ? 'Удалить сообщение у всех? Собеседник тоже его не увидит.' : 'Удалить сообщение только у тебя? У собеседника оно останется.'))) return;
        await postJSON('/api/chat', { action: 'delete', with: chatWith.uid, id: m.id, for_all: all });
        if (replyTo && replyTo.id === m.id) { replyTo = null; showReplyBar(); }
        await loadMessages(true);
      } else if (act === 'forward') openForward(m);
    } catch (e) { toast(e.message); }
  }

  function showReplyBar() {
    const bar = document.getElementById('replyBar'); if (!bar) return;
    bar.hidden = !replyTo;
    bar.innerHTML = replyTo ? `<div class="rb-text"><b>${esc(T('Ответ'))}: ${esc(replyTo.mine ? T('Ты') : chatWith.name)}</b><span>${esc(replyTo.text)}</span></div><button type="button" class="nbtn" onclick="vxCancelReply()" aria-label="${esc(T('Отменить ответ'))}">×</button>` : '';
  }
  window.vxCancelReply = () => { replyTo = null; showReplyBar(); };

  // Переслать: выбрать получателя из своих переписок или из рейтинга
  async function openForward(m) {
    const wrap = document.getElementById('chatWrap');
    const old = document.getElementById('fwdSheet'); if (old) old.remove();
    const sheet = document.createElement('div'); sheet.className = 'fwd-sheet'; sheet.id = 'fwdSheet';
    sheet.innerHTML = `<div class="fwd-head"><b>${esc(T('Переслать кому?'))}</b><button type="button" class="nbtn" aria-label="${esc(T('Закрыть'))}">×</button></div><div class="fwd-list"><div class="hint">${esc(T('Загружаем…'))}</div></div>`;
    wrap.appendChild(sheet);
    sheet.querySelector('.fwd-head button').onclick = () => sheet.remove();
    const [th, rk] = await Promise.all([postJSON('/api/chat', { action: 'threads' }).catch(() => ({ threads: [] })), getJSON('/api/rank')]);
    const seen = new Set(), people = [];
    (th.threads || []).concat(((rk && rk.list) || []).filter((r) => !r.me && r.dm)).forEach((p) => { if (!seen.has(p.uid)) { seen.add(p.uid); people.push(p); } });
    const list = sheet.querySelector('.fwd-list');
    list.innerHTML = people.length ? people.map((p) => `<button type="button" class="proj" data-uid="${esc(p.uid)}" style="text-align:left"><div class="proj-name">${esc(p.name)}</div></button>`).join('') : `<div class="hint">${esc(T('Пока некому переслать.'))}</div>`;
    list.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-uid]'); if (!b) return;
      try {
        await postJSON('/api/chat', { action: 'forward', with: chatWith.uid, id: m.id, to: b.dataset.uid });
        sheet.remove(); toast(T('Переслано') + ': ' + b.textContent.trim());
        if (b.dataset.uid === chatWith.uid) loadMessages('bottom');
      } catch (err) { toast(err.message); }
    });
  }

  window.vxOpenChat = function (uid, name) {
    if (!loggedIn()) { toast('Войди через GitHub, чтобы писать ученикам'); return; }
    chatWith = { uid: String(uid), name: String(name || '') };
    replyTo = null; lastRender = ''; msgs = [];
    shell(chatWith.name, `
      <div id="chatWrap" class="chat-wrap">
      <div class="chat-safety">${esc('Не делись телефоном, адресом и паролями. Если кто-то ведёт себя неприятно — нажми «Пожаловаться».')}</div>
      <div id="chatBox" class="chat-box" aria-live="polite"></div>
      <div id="replyBar" class="reply-bar" hidden></div>
      <div class="chat-input"><label class="sr-only" for="chatText">${esc('Сообщение')}</label><textarea id="chatText" class="inp" maxlength="500" rows="2" placeholder="${esc('Напиши сообщение...')}"></textarea><button class="go-btn" id="chatSend" onclick="vxSend()">${esc('Отправить')}</button></div>
      <div class="hint" style="font-size:11px;margin-top:6px">${esc('Нажми на сообщение: ответить, переслать, перевести или удалить.')}</div>
      <button class="outline-btn" style="margin:8px 0 0;width:100%" onclick="vxClearChat()">${esc('🧹 Очистить чат')}</button>
      <div style="display:flex;gap:8px;margin-top:8px;"><button class="outline-btn" style="margin:0;flex:1" onclick="vxBlock(false)">${esc('Заблокировать')}</button><button class="outline-btn danger-btn" style="margin:0;flex:1" onclick="vxBlock(true)">${esc('Пожаловаться')}</button></div>
      </div>`);
    loadMessages('bottom');
    clearInterval(pollTimer); pollTimer = setInterval(loadMessages, 5000);
    const ta = document.getElementById('chatText'), box = document.getElementById('chatBox');
    ta.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); window.vxSend(); }
      if (e.key === 'Escape') window.vxCancelReply();
    });
    box.addEventListener('click', (e) => {
      const act = e.target.closest('[data-act]');
      if (act && act.dataset.act === 'orig') { trans[act.dataset.id].show = false; rerender(); return; }
      if (act && act.dataset.act === 'jump') {
        const t = box.querySelector(`.msg[data-id="${CSS.escape(act.dataset.id)}"]`);
        if (t) { t.scrollIntoView({ block: 'center', behavior: 'smooth' }); t.classList.add('msg-flash'); setTimeout(() => t.classList.remove('msg-flash'), 1200); }
        return;
      }
      const el = e.target.closest('.msg[data-id]');
      if (el && !el.classList.contains('msg-del')) openMenu(el.dataset.id, el);
    });
    box.addEventListener('keydown', (e) => { const el = e.target.closest('.msg[data-id]'); if (el && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openMenu(el.dataset.id, el); } });
    box.addEventListener('scroll', closeMenu);
    document.getElementById('chatWrap').addEventListener('keydown', (e) => { if (e.key === 'Escape') closeMenu(); });
  };

  window.vxSend = async function () {
    const ta = document.getElementById('chatText'), btn = document.getElementById('chatSend');
    const text = ta.value.trim(); if (!text || !chatWith) return;
    btn.disabled = true;
    try {
      await postJSON('/api/chat', { action: 'send', with: chatWith.uid, text, reply_to: replyTo ? replyTo.id : undefined });
      ta.value = ''; replyTo = null; showReplyBar(); await loadMessages('bottom');
    } catch (e) { toast(e.message); }
    btn.disabled = false; ta.focus();
  };

  // Очистить чат: у себя (собеседник всё видит) или у обоих (переписка удаляется из базы)
  window.vxClearChat = function () {
    const wrap = document.getElementById('chatWrap'); if (!wrap || !chatWith) return;
    const old = document.getElementById('fwdSheet'); if (old) old.remove();
    const sheet = document.createElement('div'); sheet.className = 'fwd-sheet'; sheet.id = 'fwdSheet';
    sheet.innerHTML = `<div class="fwd-head"><b>${esc(T('Очистить чат?'))}</b><button type="button" class="nbtn" data-c="cancel" aria-label="${esc(T('Закрыть'))}">×</button></div>
      <div class="hint">${esc(T('Это действие нельзя отменить.'))}</div>
      <button type="button" class="outline-btn" style="margin:0" data-c="me">${esc(T('Очистить у меня'))}</button>
      <button type="button" class="outline-btn danger-btn" style="margin:0" data-c="all">${esc(T('Очистить у меня и у'))} ${esc(chatWith.name)}</button>
      <button type="button" class="outline-btn" style="margin:0" data-c="cancel">${esc(T('Отмена'))}</button>`;
    wrap.appendChild(sheet);
    sheet.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-c]'); if (!b) return;
      if (b.dataset.c === 'cancel') { sheet.remove(); return; }
      try {
        await postJSON('/api/chat', { action: 'clear', with: chatWith.uid, for_all: b.dataset.c === 'all' });
        sheet.remove(); replyTo = null; showReplyBar(); toast(T('Чат очищен')); await loadMessages(true);
      } catch (err) { toast(err.message); }
    });
    sheet.querySelector('[data-c="me"]').focus();
  };

  // ── админ-панель: кто зарегистрировался ──
  window.vxOpenAdmin = async function () {
    const title = 'Кто зарегистрировался';
    shell(title, `<div class="hint">${esc('Загружаем…')}</div>`);
    let d;
    try {
      const r = await fetch('/api/admin', { credentials: 'same-origin', headers: { Accept: 'application/json' } });
      d = await r.json(); if (!r.ok) throw new Error(d.error || 'Ошибка сервера');
    } catch (e) { shell(title, `<div class="hint">${esc(e.message)}</div>`); return; }
    const date = (t) => (t ? new Date(t).toLocaleString([], { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—');
    const stat = (n, l) => `<div class="adm-stat"><b>${esc(n)}</b><span>${esc(l)}</span></div>`;
    const ST = { login: ['Только вошёл', 'st-login'], survey: ['Прошёл опрос', 'st-survey'], skill: ['Проверил навык', 'st-skill'] };
    const row = (u) => `<div class="proj adm-row" data-st="${esc(u.status)}" data-pr="${esc(u.provider)}">
        <div style="flex:1;min-width:0"><div class="proj-name">${esc(u.name || u.gh_name || u.login || u.email)} ${u.provider === 'email' ? `<span class="adm-mail">✉ ${esc(u.email)}</span>` : `<a href="${esc(safeUrl('https://github.com/' + u.login))}" target="_blank" rel="noopener">@${esc(u.login)}</a>`}</div>
        <div><span class="adm-badge ${ST[u.status][1]}">${esc(ST[u.status][0])}</span> <span class="adm-badge ${u.provider === 'email' ? 'st-mail' : 'st-gh'}">${u.provider === 'email' ? esc('Вход по email') : 'GitHub'}</span></div>
        <div class="proj-desc">${esc([u.grade, u.city, u.goal].filter(Boolean).join(' · ') || 'опрос не пройден')}</div>
        <div class="proj-desc">${esc('Регистрация')}: ${esc(date(u.created))} · ${esc('последний визит')}: ${esc(date(u.seen))}</div>
        <div class="proj-desc">${esc('навыков')}: ${esc(u.skills)} · ${esc('переписок')}: ${esc(u.chats)}${u.public ? '' : ' · ' + esc('скрыт из рейтинга')}</div></div>
        <div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px"><div class="proj-score">${u.place ? '#' + esc(u.place) : '—'}</div><button type="button" class="adm-chip${u.teacher ? ' on' : ''}" onclick="vxToggleTeacher('${esc(u.uid)}', ${!u.teacher})">${esc(u.teacher ? 'Учитель ✓' : 'Сделать учителем')}</button>${u.uid === (ME && ME.user && ME.user.uid) ? '' : `<button type="button" class="adm-chip adm-del" data-name="${esc(u.name || u.login || u.email)}" onclick="vxAdminDelete('${esc(u.uid)}', this.dataset.name)">${esc('Удалить')}</button>`}</div></div>`;
    const reports = d.reports.length ? `<div class="lbl" style="margin-top:12px">${esc('Жалобы')} (${esc(d.reports.length)})</div>` + d.reports.map((r) => `<div class="proj-desc">${esc(date(r.at))}: uid ${esc(r.from)} → uid ${esc(r.about)}${r.note ? ' — ' + esc(r.note) : ''}</div>`).join('') : '';
    const n = (st) => d.users.filter((u) => u.status === st).length;
    const chips = [['all', 'Все', d.total], ['login', 'Только вошли', n('login')], ['survey', 'Прошли опрос', n('survey')], ['skill', 'Проверили навык', n('skill')], ['email', 'Вход по email', d.by_email || 0], ['github', 'GitHub', d.total - (d.by_email || 0)]]
      .map(([k, l, c], i) => `<button type="button" class="adm-chip${i ? '' : ' on'}" data-f="${k}">${esc(l)} · ${esc(c)}</button>`).join('');
    shell(title, `<div class="adm-stats">${stat(d.total, 'всего')}${stat(d.today, 'за сутки')}${stat(d.week, 'за неделю')}${stat(d.active_week, 'заходили за неделю')}</div>
      <div class="adm-chips">${chips}</div>
      <div class="adm-list" id="admList">${d.users.map(row).join('') || `<div class="hint">${esc('Пока никто не зарегистрировался.')}</div>`}</div>${reports}`);
    document.querySelector('.adm-chips').addEventListener('click', (e) => {
      const b = e.target.closest('[data-f]'); if (!b) return;
      document.querySelectorAll('.adm-chip').forEach((x) => x.classList.toggle('on', x === b));
      document.querySelectorAll('#admList .adm-row').forEach((r) => { const f = b.dataset.f; r.hidden = f !== 'all' && r.dataset.st !== f && r.dataset.pr !== f; });
    });
  };

  window.vxBlock = async function (report) {
    if (!chatWith) return;
    const q = report ? 'Пожаловаться на этого ученика? Он больше не сможет тебе писать.' : 'Заблокировать этого ученика? Он больше не сможет тебе писать.';
    if (!confirm(window.vxT ? vxT(q) : q)) return;
    try { await postJSON('/api/chat', { action: report ? 'report' : 'block', with: chatWith.uid }); toast(report ? 'Жалоба отправлена, ученик заблокирован' : 'Ученик заблокирован'); window.vxCloseChat(); }
    catch (e) { toast(e.message); }
  };


  // ════════════ НЕПРОЧИТАННЫЕ СООБЩЕНИЯ ════════════
  let unreadTimer = null;
  function setBadge(n) {
    ['inboxBadge', 'tabBadge'].forEach((id) => {
      const b = document.getElementById(id); if (!b) return;
      b.hidden = !n; b.textContent = n > 99 ? '99+' : String(n || '');
    });
    const ib = document.querySelector('.inbox-btn');
    if (ib) ib.setAttribute('aria-label', (window.vxT ? vxT('Сообщения') : 'Сообщения') + (n ? ` (${n})` : ''));
  }
  async function refreshUnread() {
    if (!loggedIn()) { setBadge(0); return; }
    try { const r = await postJSON('/api/chat', { action: 'unread' }); setBadge(r.total || 0); } catch (e) { /* сеть — попробуем позже */ }
  }
  window.vxRefreshUnread = refreshUnread;
  function startUnread() {
    refreshUnread(); clearInterval(unreadTimer);
    unreadTimer = setInterval(() => { if (!document.hidden) refreshUnread(); }, 30000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshUnread(); });
  }

  // ════════════ КЛАСС УЧЕНИКА ════════════
  function renderClassCard() {
    const card = document.getElementById('classCard'); if (!card) return;
    if (!loggedIn()) { card.hidden = true; return; }
    card.hidden = false;
    const T = (x) => (window.vxT ? vxT(x) : x);
    const c = ME.my_class;
    card.innerHTML = c
      ? `<div class="lbl">${esc('Мой класс')}</div>
         <div class="proj" style="margin-top:8px"><div style="flex:1;min-width:0"><div class="proj-name">${esc(c.name)}</div><div class="proj-desc">${esc(T('Учитель'))}: ${esc(c.teacher)}</div></div></div>
         <div class="hint" style="margin-top:8px">${esc('Учитель видит твоё имя, класс, проверенные навыки, баллы и последний визит. Сообщения и пароль он не видит.')}</div>
         <button class="outline-btn" style="margin-top:8px" onclick="vxLeaveClass()">${esc('Выйти из класса')}</button>`
      : `<div class="lbl">${esc('Мой класс')}</div>
         <div class="hint" style="margin:6px 0 8px">${esc('Учитель дал код класса? Введи его — учитель будет видеть твой прогресс: имя, класс, проверенные навыки, баллы и последний визит. Сообщения и пароль он не видит.')}</div>
         <div class="chat-input" style="margin-top:0"><label class="sr-only" for="classCode">${esc('Код класса')}</label><input id="classCode" class="inp" maxlength="8" placeholder="${esc(T('Код класса, например K7PQ2M'))}" style="text-transform:uppercase"><button class="go-btn" onclick="vxJoinClass()">${esc('Вступить')}</button></div>`;
  }
  window.vxJoinClass = async function () {
    const code = (document.getElementById('classCode').value || '').trim();
    if (!code) return;
    try { const r = await postJSON('/api/class', { action: 'join', code }); ME.my_class = r.my_class; renderClassCard(); toast((window.vxT ? vxT('Ты в классе') : 'Ты в классе') + ': ' + r.my_class.name); }
    catch (e) { toast(e.message); }
  };
  window.vxLeaveClass = async function () {
    if (!confirm(window.vxT ? vxT('Выйти из класса? Учитель перестанет видеть твой прогресс.') : 'Выйти из класса? Учитель перестанет видеть твой прогресс.')) return;
    try { await postJSON('/api/class', { action: 'leave' }); ME.my_class = null; renderClassCard(); toast('Ты вышел из класса'); }
    catch (e) { toast(e.message); }
  };

  // ════════════ КАБИНЕТ УЧИТЕЛЯ ════════════
  const fmtDate = (t) => (t ? new Date(t).toLocaleDateString([], { day: '2-digit', month: '2-digit', year: 'numeric' }) : '—');
  window.vxOpenTeacher = async function () {
    const T = (x) => (window.vxT ? vxT(x) : x);
    const title = 'Кабинет учителя';
    shell(title, `<div class="hint">${esc('Загружаем…')}</div>`);
    let d;
    try { d = await postJSON('/api/class', { action: 'list' }); } catch (e) { shell(title, `<div class="hint">${esc(e.message)}</div>`); return; }
    const list = d.classes.map((c) => `<button type="button" class="proj" style="text-align:left" onclick="vxOpenClass('${esc(c.code)}')">
        <div style="flex:1;min-width:0"><div class="proj-name">${esc(c.name)}</div><div class="proj-desc">${esc(T('Код'))}: <b class="class-code">${esc(c.code)}</b> · ${esc(T('учеников'))}: ${esc(c.students)}</div></div><div class="proj-score">›</div></button>`).join('');
    shell(title, `
      <div class="lbl">${esc('Новый класс')}</div>
      <div class="chat-input" style="margin-top:6px"><label class="sr-only" for="newClass">${esc('Название класса')}</label><input id="newClass" class="inp" maxlength="60" placeholder="${esc(T('Например: 11 А, информатика'))}"><button class="go-btn" onclick="vxCreateClass()">${esc('Создать')}</button></div>
      <div class="lbl" style="margin-top:14px">${esc('Мои классы')}</div>
      <div class="adm-list" style="margin-top:6px">${list || `<div class="hint">${esc('Пока нет классов. Создай первый — Verix даст код, который нужно раздать ученикам.')}</div>`}</div>
      <div class="hint" style="margin-top:10px">${esc('Как это работает: ученик входит в Verix, открывает «Рейтинги → Мой класс» и вводит код. Без кода учитель ничего не видит.')}</div>`);
  };
  window.vxCreateClass = async function () {
    const name = (document.getElementById('newClass').value || '').trim();
    try { const r = await postJSON('/api/class', { action: 'create', name }); toast((window.vxT ? vxT('Класс создан. Код') : 'Класс создан. Код') + ': ' + r.code); window.vxOpenClass(r.code); }
    catch (e) { toast(e.message); }
  };
  window.vxOpenClass = async function (code) {
    const T = (x) => (window.vxT ? vxT(x) : x);
    shell('Класс', `<div class="hint">${esc('Загружаем…')}</div>`);
    let d;
    try { d = await postJSON('/api/class', { action: 'class', code }); } catch (e) { shell('Класс', `<div class="hint">${esc(e.message)}</div>`); return; }
    const s = d.summary;
    const stat = (n, l) => `<div class="adm-stat"><b>${esc(n)}</b><span>${esc(l)}</span></div>`;
    const rows = d.students.map((st) => `<div class="proj adm-row">
        <div style="flex:1;min-width:0">
          <div class="proj-name">${esc(st.name)}${st.github ? ` <a href="${esc(safeUrl('https://github.com/' + st.github))}" target="_blank" rel="noopener">@${esc(st.github)}</a>` : ''}</div>
          <div class="proj-desc">${esc([st.grade, st.goal].filter(Boolean).join(' · ') || 'опрос не пройден')}</div>
          <div class="proj-desc">${esc(T('навыков'))}: ${esc(st.skills.length)}${st.skills.length ? ` · ${esc(T('средний балл'))}: ${esc(st.avg)}` : ''} · ${esc(T('последний визит'))}: ${esc(fmtDate(st.seen))}</div>
          ${st.skills.length ? `<div class="tc-skills">${st.skills.slice(0, 4).map((k) => `<a class="tc-skill" href="${esc(safeUrl(k.repo))}" target="_blank" rel="noopener">${esc(k.skill)} · ${esc(k.score)}</a>`).join('')}</div>` : ''}
        </div>
        <div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px"><div class="proj-score">${esc(st.rep)}</div><button type="button" class="nbtn" title="${esc(T('Убрать из класса'))}" aria-label="${esc(T('Убрать из класса'))}" onclick="vxRemoveStudent('${esc(d.code)}','${esc(st.uid)}')">×</button></div>
      </div>`).join('');
    shell(d.name, `
      <button class="outline-btn" style="margin:0 0 10px" onclick="vxOpenTeacher()">← ${esc('Мои классы')}</button>
      <div class="class-code-box">${esc(T('Код для учеников'))}: <b class="class-code">${esc(d.code)}</b> <button type="button" class="nbtn" onclick="navigator.clipboard.writeText('${esc(d.code)}').then(()=>toast(window.vxT?vxT('Скопировано'):'Скопировано'))" aria-label="${esc(T('Копировать'))}">⧉</button></div>
      <div class="adm-stats">${stat(s.total, 'учеников')}${stat(s.with_skills, 'с проверенным кодом')}${stat(s.avg_score || '—', 'средний балл')}${stat(s.active_week, 'заходили за неделю')}</div>
      <div class="adm-list">${rows || `<div class="hint">${esc('В классе пока нет учеников. Раздай код — ученики введут его в «Рейтинги → Мой класс».')}</div>`}</div>
      <button class="outline-btn danger-btn" style="margin-top:12px" onclick="vxDeleteClass('${esc(d.code)}')">${esc('Удалить класс')}</button>`);
  };
  window.vxRemoveStudent = async function (code, uid) {
    if (!confirm(window.vxT ? vxT('Убрать ученика из класса?') : 'Убрать ученика из класса?')) return;
    try { await postJSON('/api/class', { action: 'remove', code, uid }); window.vxOpenClass(code); } catch (e) { toast(e.message); }
  };
  window.vxDeleteClass = async function (code) {
    if (!confirm(window.vxT ? vxT('Удалить класс? Ученики выйдут из него, их аккаунты останутся.') : 'Удалить класс? Ученики выйдут из него, их аккаунты останутся.')) return;
    try { await postJSON('/api/class', { action: 'delete_class', code }); window.vxOpenTeacher(); } catch (e) { toast(e.message); }
  };
  window.vxToggleTeacher = async function (uid, on) {
    try { await postJSON('/api/class', { action: 'grant', uid, on }); toast(on ? 'Роль учителя выдана' : 'Роль учителя снята'); window.vxOpenAdmin(); } catch (e) { toast(e.message); }
  };


  // ════════════ УДАЛЕНИЕ АККАУНТА ════════════
  window.vxDeleteAccount = async function () {
    const T = (x) => (window.vxT ? vxT(x) : x);
    if (!confirm(T('Удалить аккаунт навсегда? Профиль, проверенные навыки, место в рейтинге и все переписки будут удалены. Это нельзя отменить.'))) return;
    const word = prompt(T('Чтобы подтвердить, напиши слово УДАЛИТЬ'));
    if (!word || word.trim().toUpperCase() !== T('УДАЛИТЬ').toUpperCase()) { toast(T('Удаление отменено')); return; }
    try {
      if (loggedIn()) await postJSON('/api/profile', { action: 'delete_account', confirm: 'DELETE' });
      // данные в этом браузере тоже стираем
      ['p', 'skills', 'matches', 'apps', 'xp_log', 'session', 'account', 'roadmap', 'opp_filter', 'rm_hours'].forEach((k) => store.del(k));
      try { localStorage.clear(); } catch (e) { /* ничего */ }
      alert(T('Аккаунт удалён. Спасибо, что пользовался Verix.'));
      location.href = '/';
    } catch (e) { toast(e.message); }
  };
  window.vxAdminDelete = async function (uid, name) {
    const T = (x) => (window.vxT ? vxT(x) : x);
    if (!confirm(T('Удалить аккаунт навсегда?') + ' ' + name)) return;
    try { await postJSON('/api/class', { action: 'delete_user', uid }); toast(T('Аккаунт удалён')); window.vxOpenAdmin(); } catch (e) { toast(e.message); }
  };

  // ── запуск ──
  document.addEventListener('DOMContentLoaded', async () => {
    const q = new URLSearchParams(location.search), st = q.get('login');
    if (st) {
      history.replaceState(null, '', location.pathname);
      if (st === 'error') toast('Не получилось войти через GitHub. Попробуй ещё раз.');
      if (st === 'new') toast('Аккаунт создан. Добро пожаловать!');
      if (st === 'unavailable') toast('Вход через GitHub ещё не настроен на сервере');
    }
    const data = await getJSON('/api/me');
    // Кнопку входа показываем, только если сервер ответил, что вход через GitHub настроен
    window.vxServerReady = !!(data && data.ready); // есть сервер с аккаунтами — вход по email тоже идёт через него
    document.querySelectorAll('.gh-only').forEach((el) => { el.hidden = !(data && data.ready); });
    if (data && data.user) {
      ME = data; mergeServer(data);
      store.set('session', { email: data.user.email || data.user.login, github: data.user.provider === 'github', server: true, at: Date.now() });
      if (st === 'ok') toast(data.user.provider === 'github' ? 'Ты вошёл через GitHub: ' + data.user.login : 'Ты вошёл: ' + data.user.email);
      if (window.showApp) showApp();
      renderProfile(); renderSavedSkills();
      // профиль из опроса, заполненный до входа, отправляем на сервер
      if (!(data.profile && data.profile.name) && loadP().onboarded) syncProfile();
      startUnread();
    } else if (data && data.ready) {
      const sess = store.get('session', null), acc = store.get('account', null);
      if (sess && sess.server) {
        // серверная сессия истекла — просим войти заново
        store.del('session');
        document.getElementById('app').style.display = 'none';
        document.getElementById('loginScreen').style.display = 'flex';
      } else if (sess && !sess.demo && acc && acc.email && acc.email === sess.email && loadP().onboarded) {
        // (кто ещё не прошёл опрос, увидит перенос в следующий раз — два окна сразу не показываем)
        // старый аккаунт, который жил только в этом браузере, — переносим на сервер
        setTimeout(() => vxOfferMigrate(acc.email), 600);
      }
    }
    renderRankings();
  });

  window.vxOfferMigrate = function (email) {
    const T = (x) => (window.vxT ? vxT(x) : x);
    shell('Сохрани свой аккаунт', `
      <div class="hint" style="margin-bottom:10px">${esc(T('Мы обновили Verix: теперь аккаунт хранится на сервере и работает на любом устройстве. Введи пароль от своего аккаунта, чтобы перенести профиль. Это нужно один раз.'))}</div>
      <div class="proj-desc" style="margin-bottom:8px">✉ ${esc(email)}</div>
      <label class="sr-only" for="migPass">${esc('Пароль')}</label>
      <input type="password" id="migPass" class="inp" placeholder="${esc(T('Твой пароль'))}" autocomplete="current-password">
      <label class="f-check show-pass"><input type="checkbox" onchange="document.getElementById('migPass').type=this.checked?'text':'password'"> ${esc(T('Показать пароль'))}</label>
      <div id="migErr" class="form-error" role="alert"></div>
      <button class="go-btn" id="migBtn" style="margin-top:10px" onclick="vxDoMigrate()">${esc(T('Перенести аккаунт'))}</button>
      <button class="outline-btn" style="margin-top:8px" onclick="vxCloseChat()">${esc(T('Позже'))}</button>`);
    const inp = document.getElementById('migPass');
    inp.focus();
    inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') window.vxDoMigrate(); });
  };

  window.vxDoMigrate = async function () {
    const T = (x) => (window.vxT ? vxT(x) : x);
    const acc = store.get('account', null), pass = document.getElementById('migPass').value, err = document.getElementById('migErr');
    if (!acc) return;
    // пароль проверяем по старому хешу в браузере — чужой пароль перенести нельзя
    if ((await hashPass(acc.email, pass)) !== acc.hash) { err.textContent = T('Неверный пароль'); return; }
    document.getElementById('migBtn').disabled = true;
    try {
      let r = await fetch('/api/auth/email', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mode: 'register', email: acc.email, password: pass }) });
      const d = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(d.error || 'Ошибка сервера');
      location.href = '/?login=ok'; // после входа профиль из этого браузера сам отправится на сервер
    } catch (e) { err.textContent = T(e.message); document.getElementById('migBtn').disabled = false; }
  };

  // Синхронизация после опроса и редактирования профиля
  const wrap = (name) => { const f = window[name]; if (typeof f !== 'function') return; window[name] = function () { const r = f.apply(this, arguments); setTimeout(syncProfile, 50); return r; }; };
  document.addEventListener('DOMContentLoaded', () => { wrap('vxObSave'); wrap('applyProfile'); });
  // Выход: и из браузера, и с сервера
  document.addEventListener('DOMContentLoaded', () => {
    const f = window.logout;
    window.logout = function () { const was = loggedIn(); f(); if (was) location.href = '/api/auth/logout'; };
  });
})();
