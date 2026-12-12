/* Той шақыру — сайт-шаблон. Барлық дерек config.json-да. */
(function () {
  "use strict";

  var MONTHS_KK = ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"];
  var MONTHS_KK_NOM = ["Қаңтар", "Ақпан", "Наурыз", "Сәуір", "Мамыр", "Маусым", "Шілде", "Тамыз", "Қыркүйек", "Қазан", "Қараша", "Желтоқсан"];
  var MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"];
  var MONTHS_RU_NOM = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"];
  var RU_MONTH_STEMS = ["январ", "феврал", "март", "апрел", "ма", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"];

  var T = {
    kk: {
      open: "Ашу", invitation: "Шақыру",
      greeting: "Құрметті ағайын-туыс, құда-жекжат, дос-жарандар!",
      invite: "Сіздерді аяулы қызымыз <b class=\"gold\">{есімдер_ілік}</b> {той_түрі_кіші} тойына арналған салтанатты ақ дастарханымыздың қадірлі қонағы болуға шақырамыз!",
      cd_title: "Тойға дейін", cd: ["күн", "сағат", "минут", "секунд"], cd_done: "Той басталды!",
      cal_title: "Той күні", weekdays: ["Дс", "Сс", "Ср", "Бс", "Жм", "Сб", "Жс"],
      weekdays_full: ["Дүйсенбі", "Сейсенбі", "Сәрсенбі", "Бейсенбі", "Жұма", "Сенбі", "Жексенбі"],
      day_label: "Күні", time_label: "Басталуы",
      addr_title: "Мекенжайымыз", open2gis: "2GIS-те ашу",
      rsvp_eyebrow: "Анкета", rsvp_title: "Келетініңізді растаңыз",
      name_label: "Аты-жөніңіз", name_ph: "Мысалы: Асқар Нұрланұлы",
      opts: ["Келемін", "Жұбайыммен барамын", "Өкінішке орай, келе алмаймын"],
      send: "Жіберу", sending: "Жіберілуде…", wa_btn: "WhatsApp арқылы жіберу",
      thanks_big: "Рақмет!", thanks: "Жауабыңыз қабылданды. Сізді күтеміз!", thanks_no: "Жауабыңызға рақмет!", again: "Жауапты өзгерту",
      err_name: "Аты-жөніңізді жазыңыз", err_opt: "Жауап нұсқасын таңдаңыз", err_send: "Жіберу сәтсіз болды. WhatsApp арқылы жіберіп көріңіз.",
      wa_text: "Сәлеметсіз бе! {есімдер} – {той_түрі} тойына шақыруға жауап:\nАты-жөні: {name}\nЖауабы: {answer}",
      hosts_label: "Той иелері:", final: "Келіңіздер, күтеміз!",
      music_on: "Музыканы өшіру", music_off: "Музыканы қосу",
      date_fmt: function (d) { return d.getDate() + " " + MONTHS_KK[d.getMonth()] + " " + d.getFullYear() + " ж."; },
      month_nom: MONTHS_KK_NOM
    },
    ru: {
      open: "Открыть", invitation: "Приглашение",
      greeting: "Дорогие родные, сваты, друзья!",
      invite: "Приглашаем вас стать почётными гостями праздничного дастархана, посвящённого торжеству «{той_түрі}» нашей любимой дочери <b class=\"gold\">{есімдер}</b>!",
      cd_title: "До торжества", cd: ["дней", "часов", "минут", "секунд"], cd_done: "Торжество началось!",
      cal_title: "День торжества", weekdays: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
      weekdays_full: ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
      day_label: "День", time_label: "Начало",
      addr_title: "Адрес", open2gis: "Открыть в 2GIS",
      rsvp_eyebrow: "Анкета", rsvp_title: "Подтвердите присутствие",
      name_label: "Ваше имя и фамилия", name_ph: "Например: Аскар Нурланов",
      opts: ["Приду", "Приду с супругом / супругой", "К сожалению, не смогу прийти"],
      send: "Отправить", sending: "Отправляем…", wa_btn: "Отправить через WhatsApp",
      thanks_big: "Спасибо!", thanks: "Ваш ответ получен. Ждём вас!", thanks_no: "Спасибо за ответ!", again: "Изменить ответ",
      err_name: "Напишите, пожалуйста, имя", err_opt: "Выберите вариант ответа", err_send: "Не удалось отправить. Попробуйте через WhatsApp.",
      wa_text: "Здравствуйте! Ответ на приглашение: {есімдер} – {той_түрі}\nИмя: {name}\nОтвет: {answer}",
      hosts_label: "Хозяева торжества:", final: "Приходите, ждём вас!",
      music_on: "Выключить музыку", music_off: "Включить музыку",
      date_fmt: function (d) { return d.getDate() + " " + MONTHS_RU[d.getMonth()] + " " + d.getFullYear() + " г."; },
      month_nom: MONTHS_RU_NOM
    }
  };
  var RU_PLURAL = [["день", "дня", "дней"], ["час", "часа", "часов"], ["минута", "минуты", "минут"], ["секунда", "секунды", "секунд"]];
  function ruPlural(n, forms) { var a = n % 10, b = n % 100; return forms[(a === 1 && b !== 11) ? 0 : (a >= 2 && a <= 4 && (b < 10 || b >= 20)) ? 1 : 2]; }

  /* Ілік септік: Аружан → Аружанның, Әсем → Әсемнің, Айгүл → Айгүлдің */
  function genitive(name) {
    name = (name || "").trim(); if (!name) return name;
    var low = name.toLowerCase(), hard = true, i, ch;
    for (i = low.length - 1; i >= 0; i--) { ch = low[i]; if ("аоұыяю".indexOf(ch) >= 0) { hard = true; break; } if ("әөүіеэ".indexOf(ch) >= 0) { hard = false; break; } }
    var last = low[low.length - 1], suf;
    if ("аәоөұүыіеэиуяю".indexOf(last) >= 0 || "мнң".indexOf(last) >= 0) suf = hard ? "ның" : "нің";
    else if ("жзлрй".indexOf(last) >= 0) suf = hard ? "дың" : "дің";
    else suf = hard ? "тың" : "тің";
    return name + suf;
  }

  /* "15 наурыз 2027" / "15 марта 2027" / "2027-03-15" */
  function parseDate(s, time, tz) {
    s = (s || "").trim(); var y, m, d, mm;
    if ((mm = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/))) { y = +mm[1]; m = +mm[2] - 1; d = +mm[3]; }
    else if ((mm = s.match(/^(\d{1,2})[\s.]+([^\s\d.]+)[\s.]+(\d{4})/))) {
      d = +mm[1]; y = +mm[3]; var w = mm[2].toLowerCase(); m = -1;
      MONTHS_KK.forEach(function (x, i) { if (m < 0 && w.indexOf(x.slice(0, 4)) === 0) m = i; });
      if (m < 0) RU_MONTH_STEMS.forEach(function (x, i) { if (m < 0 && w.indexOf(x) === 0) m = i; });
    } else if ((mm = s.match(/^(\d{1,2})\.(\d{1,2})\.(\d{4})/))) { d = +mm[1]; m = +mm[2] - 1; y = +mm[3]; }
    if (y == null || m < 0) return null;
    var t = (time || "00:00").match(/(\d{1,2})[:.](\d{2})/) || [0, 0, 0];
    var p = function (n) { return (n < 10 ? "0" : "") + n; };
    var iso = y + "-" + p(m + 1) + "-" + p(d) + "T" + p(+t[1]) + ":" + t[2] + ":00" + (tz || "+05:00");
    return { y: y, m: m, d: d, at: new Date(iso), local: new Date(y, m, d) };
  }

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]; }); }
  function fill(tpl, vars, html) {
    return tpl.replace(/\{([^{}]+)\}/g, function (all, k) { return k in vars ? (html ? esc(vars[k]) : vars[k]) : all; });
  }
  function nw(html) { return html.replace(/(^|[\s>])([^\s<>]+-[^\s<>]+)/g, '$1<span class="nw">$2</span>'); }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function h(html) { var t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; }

  var timers = [], cfg, lang, D, vars, audio, root = document.getElementById("app");

  fetch("config.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (c) {
    cfg = c;
    document.body.dataset.palette = ["ақ-алтын", "көк-алтын", "қызыл-алтын"].indexOf(c["түс_палитрасы"]) >= 0 ? c["түс_палитрасы"] : "көк-алтын";
    var mode = (c["тіл"] || "kk").toLowerCase();
    var saved = null; try { saved = localStorage.getItem("toy-lang"); } catch (e) {}
    lang = mode === "ru" ? "ru" : mode === "kk" ? "kk" : (saved === "ru" ? "ru" : "kk");
    D = parseDate(c["күні"], c["уақыты"], c["уақыт_белдеуі"]);
    var tt = (c["той_түрі"] || "").trim();
    vars = {
      "есімдер": c["есімдер"] || "", "есімдер_ілік": genitive(c["есімдер"] || ""),
      "той_түрі": tt, "той_түрі_кіші": tt.charAt(0).toLowerCase() + tt.slice(1), "той_иелері": c["той_иелері"] || ""
    };
    // мәтіндерді config арқылы өзгертуге болады: "мәтіндер": {"kk": {...}, "ru": {...}}
    var ov = c["мәтіндер"] || {};
    ["kk", "ru"].forEach(function (l) { if (ov[l]) Object.keys(ov[l]).forEach(function (k) { T[l][k] = ov[l][k]; }); });
    build(mode === "екеуі" || mode === "both" || mode === "kk-ru");
  }).catch(function (e) {
    root.innerHTML = '<div class="loading">config.json оқылмады</div>'; console.error(e);
  });

  function build(bilingual) {
    var L = T[lang], c = cfg;
    document.documentElement.lang = lang;
    document.title = (c["есімдер"] || "") + " — " + (c["той_түрі"] || L.invitation);
    var photos = (c["фото"] || []).filter(Boolean).slice(0, 5);
    var dateStr = D ? L.date_fmt(D.local) : (c["күні"] || "");

    var html = "";
    // 1. обложка
    html += '<header class="cover' + (photos.length ? " has-photo" : "") + '" id="cover">' +
      (photos.length ? '<div class="photos">' + photos.map(function (p, i) { return '<img src="' + esc(p) + '" alt="" ' + (i ? 'loading="lazy"' : 'fetchpriority="high"') + '>'; }).join("") + "</div>" : "") +
      '<i class="orn orn-medallion medallion"></i><div class="frame"></div>' +
      '<i class="orn orn-corner tl"></i><i class="orn orn-corner tr"></i><i class="orn orn-corner bl"></i><i class="orn orn-corner br"></i>' +
      '<i class="orn orn-shanyraq shanyraq"></i>' +
      '<div class="eyebrow">' + esc(c["той_түрі"] || L.invitation) + "</div>" +
      '<h1 class="names gold">' + esc(c["есімдер"]) + "</h1>" +
      '<i class="orn orn-divider"></i>' +
      '<div class="cover-date">' + esc(dateStr) + (c["уақыты"] ? " · " + esc(c["уақыты"]) : "") + "</div>" +
      '<button class="btn open-btn" type="button" id="openBtn">' + esc(L.open) + "</button>" +
      '<div class="scroll-hint"></div></header>';

    html += "<main>";
    // 2. шақыру
    html += '<section id="invite"><i class="orn orn-shanyraq reveal" style="width:64px;height:64px;margin:0 auto 18px"></i>' +
      '<p class="greeting gold reveal" style="--d:.1s">' + nw(esc(L.greeting)) + "</p>" +
      '<i class="orn orn-divider reveal" style="--d:.2s"></i>' +
      '<p class="invite reveal" style="--d:.3s">' + nw(fill(L.invite, vars, true)) + "</p></section>";
    // 3. таймер
    if (D) {
      html += '<section id="countdown"><div class="eyebrow reveal">' + esc(L.cd_title) + "</div>" +
        '<div class="countdown reveal" style="--d:.15s">' + [0, 1, 2, 3].map(function (i) {
          return '<div class="cd"><span class="num" data-i="' + i + '">00</span><span class="lbl" data-l="' + i + '">' + esc(L.cd[i]) + "</span></div>";
        }).join("") + '</div><div class="cd-done gold" hidden>' + esc(L.cd_done) + "</div></section>";
      // 4. күнтізбе
      html += '<section id="calendar"><div class="eyebrow reveal">' + esc(L.cal_title) + "</div>" +
        '<div class="card cal reveal" style="--d:.15s">' + calendarHTML(L) + "</div></section>";
    }
    // 5. мекенжай
    var link = (c["2gis_сілтеме"] || "").trim();
    var gis = link || ("https://2gis.kz/search/" + encodeURIComponent(c["мекенжай"] || ""));
    html += '<section id="address"><svg class="pin reveal" viewBox="0 0 46 58" aria-hidden="true"><defs><linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--g1)"/><stop offset=".45" stop-color="var(--g2)"/><stop offset="1" stop-color="var(--g1)"/></linearGradient></defs>' +
      '<path fill="url(#pg)" d="M23 0C10.3 0 0 10 0 22.6 0 39 23 58 23 58s23-19 23-35.4C46 10 35.7 0 23 0zm0 32a9.5 9.5 0 110-19 9.5 9.5 0 010 19z"/></svg>' +
      '<div class="eyebrow reveal" style="--d:.1s">' + esc(L.addr_title) + "</div>" +
      '<p class="address reveal" style="--d:.2s">' + esc(c["мекенжай"]) + "</p>" +
      '<a class="btn reveal" style="--d:.3s" href="' + esc(gis) + '" target="_blank" rel="noopener">' + esc(L.open2gis) + "</a></section>";
    // 6. анкета
    var hasScript = !!(c["google_script_url"] || "").trim(), wa = (c["whatsapp_нөмір"] || "").replace(/\D/g, "");
    html += '<section id="rsvp"><div class="eyebrow reveal">' + esc(L.rsvp_eyebrow) + "</div>" +
      '<h2 class="gold reveal" style="--d:.1s">' + esc(L.rsvp_title) + "</h2>" +
      '<div class="card reveal" style="--d:.2s;margin-top:26px" id="rsvpCard"><form id="rsvpForm" novalidate>' +
      '<label class="fl" for="gname">' + esc(L.name_label) + "</label>" +
      '<input type="text" id="gname" name="name" autocomplete="name" maxlength="80" placeholder="' + esc(L.name_ph) + '">' +
      '<div class="opts">' + L.opts.map(function (o, i) {
        return '<label class="opt"><input type="radio" name="answer" value="' + i + '"><span class="dot"></span><span>' + esc(o) + "</span></label>";
      }).join("") + "</div>" +
      '<div class="form-actions">' +
      (hasScript || !wa ? '<button class="btn" type="submit" id="sendBtn">' + esc(L.send) + "</button>" : "") +
      (wa ? '<button class="btn' + (hasScript ? " ghost" : "") + '" type="button" id="waBtn">' + waIcon() + esc(hasScript ? L.wa_btn : L.send) + "</button>" : "") +
      '</div><div class="err" id="err"></div></form>' +
      '<div class="thanks"><i class="orn orn-shanyraq" style="width:56px;height:56px;margin:0 auto"></i><div class="big gold">' + esc(L.thanks_big) + '</div><p id="thanksTxt"></p>' +
      '<button class="btn ghost" type="button" id="againBtn">' + esc(L.again) + "</button></div></div></section>";
    // 7. финал
    html += '<section class="final" id="final"><i class="orn orn-shanyraq shanyraq reveal"></i>' +
      '<div class="eyebrow reveal" style="--d:.1s">' + esc(L.hosts_label) + "</div>" +
      '<p class="hosts reveal" style="--d:.2s">' + esc(c["той_иелері"]) + "</p>" +
      '<i class="orn orn-divider reveal" style="--d:.3s"></i>' +
      '<p class="final-call gold reveal" style="--d:.4s">' + esc(L.final) + "</p></section>";
    html += "</main>";
    var wm = c["су_белгісі_қосулы"] === false ? "" : (c["су_белгісі"] || "");
    html += "<footer>" + (wm ? esc(wm) : "") + "</footer>";

    timers.forEach(clearInterval); timers = [];
    root.innerHTML = html;
    if (bilingual) langSwitch();
    musicButton();
    reveal();
    if (photos.length) slideshow();
    if (D) { lastCd = []; countdown(); timers.push(setInterval(countdown, 1000)); }
    rsvp(hasScript, wa);

    var opened = sessionStorage.getItem("toy-opened") === "1";
    if (opened) $("#cover").classList.add("opened"); else document.body.classList.add("locked");
    $("#openBtn").addEventListener("click", function () {
      sessionStorage.setItem("toy-opened", "1");
      document.body.classList.remove("locked"); $("#cover").classList.add("opened");
      playMusic(true);
      setTimeout(function () { $("#invite").scrollIntoView({ behavior: "smooth" }); }, 350);
    });
  }

  function calendarHTML(L) {
    var first = new Date(D.y, D.m, 1), days = new Date(D.y, D.m + 1, 0).getDate();
    var shift = (first.getDay() + 6) % 7, out = "";
    out += '<div class="cal-head gold">' + esc(L.month_nom[D.m]) + "<span>" + D.y + "</span></div><div class=\"cal-grid\">";
    L.weekdays.forEach(function (w) { out += '<div class="wd">' + esc(w) + "</div>"; });
    for (var i = 0; i < shift; i++) out += "<div></div>";
    for (var d = 1; d <= days; d++) {
      var wd = (shift + d - 1) % 7;
      out += '<div class="d' + (wd >= 5 ? " we" : "") + (d === D.d ? " mark" : "") + '"><span>' + d + "</span></div>";
    }
    out += "</div>";
    var wdFull = L.weekdays_full[(D.local.getDay() + 6) % 7];
    out += '<div class="cal-foot"><div><small>' + esc(L.day_label) + "</small>" + esc(wdFull) + "</div>" +
      (cfg["уақыты"] ? "<div><small>" + esc(L.time_label) + "</small>" + esc(cfg["уақыты"]) + "</div>" : "") + "</div>";
    return out;
  }

  var lastCd = [];
  function countdown() {
    var diff = Math.max(0, D.at - new Date()), s = Math.floor(diff / 1000);
    var v = [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60];
    if (diff <= 0) { $(".countdown").hidden = true; $(".cd-done").hidden = false; return; }
    v.forEach(function (n, i) {
      var el = $('.num[data-i="' + i + '"]'); if (!el) return;
      var txt = (n < 10 ? "0" : "") + n;
      if (lastCd[i] !== txt) { el.textContent = txt; el.classList.remove("tick"); void el.offsetWidth; el.classList.add("tick"); lastCd[i] = txt; }
      if (lang === "ru") $('.lbl[data-l="' + i + '"]').textContent = ruPlural(n, RU_PLURAL[i]);
    });
  }

  function reveal() {
    var els = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) { els.forEach(function (e) { e.classList.add("in"); }); return; }
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: 0.15, rootMargin: "0px 0px -6% 0px" });
    els.forEach(function (e) { io.observe(e); });
  }

  function slideshow() {
    var imgs = document.querySelectorAll(".cover .photos img"), i = 0;
    imgs[0].classList.add("on");
    if (imgs.length < 2) return;
    timers.push(setInterval(function () { imgs[i].classList.remove("on"); i = (i + 1) % imgs.length; imgs[i].classList.add("on"); }, 6000));
  }

  function musicButton() {
    var src = (cfg["музыка"] || "").trim();
    var btn = h('<button class="music" type="button" aria-label=""><span class="bars"><i></i><i></i><i></i><i></i></span><span class="off-line"></span></button>');
    document.body.appendChild(btn);
    if (!src) { btn.hidden = true; return; }
    audio = new Audio(src); audio.loop = true; audio.preload = "auto"; audio.volume = 0.8;
    var sync = function () { var on = !audio.paused; btn.classList.toggle("on", on); btn.setAttribute("aria-label", on ? T[lang].music_on : T[lang].music_off); };
    audio.addEventListener("play", sync); audio.addEventListener("pause", sync); sync();
    btn.addEventListener("click", function () { audio.paused ? playMusic(true) : audio.pause(); });
  }
  function playMusic() { if (audio) { var p = audio.play(); if (p && p.catch) p.catch(function () {}); } }

  function langSwitch() {
    var box = h('<div class="lang"><button type="button" data-l="kk">ҚАЗ</button><button type="button" data-l="ru">РУС</button></div>');
    box.querySelectorAll("button").forEach(function (b) {
      b.classList.toggle("act", b.dataset.l === lang);
      b.addEventListener("click", function () {
        if (b.dataset.l === lang) return;
        try { localStorage.setItem("toy-lang", b.dataset.l); } catch (e) {}
        var y = window.scrollY, playing = audio && !audio.paused, t = audio ? audio.currentTime : 0;
        lang = b.dataset.l;
        if (audio) audio.pause();
        document.querySelectorAll(".music, .lang").forEach(function (n) { n.remove(); });
        build(true);
        if (audio) { audio.currentTime = t; if (playing) playMusic(); }
        document.querySelectorAll(".reveal").forEach(function (e) { e.classList.add("in"); });
        window.scrollTo(0, y);
      });
    });
    document.body.appendChild(box);
  }

  function rsvp(hasScript, wa) {
    var L = T[lang], form = $("#rsvpForm"), card = $("#rsvpCard"), err = $("#err");
    var key = "toy-rsvp-" + location.pathname;
    try { var prev = JSON.parse(localStorage.getItem(key) || "null"); if (prev) done(prev.answer); } catch (e) {}

    function collect() {
      var name = $("#gname").value.trim(), a = form.querySelector("input[name=answer]:checked");
      if (!name) { err.textContent = L.err_name; $("#gname").focus(); return null; }
      if (!a) { err.textContent = L.err_opt; return null; }
      err.textContent = ""; return { name: name, answer: +a.value };
    }
    function done(ans) {
      $("#thanksTxt").textContent = ans === 2 ? L.thanks_no : L.thanks;
      card.classList.add("sent");
    }
    function save(r) { try { localStorage.setItem(key, JSON.stringify(r)); } catch (e) {} }
    function openWA(r) {
      var txt = fill(L.wa_text, Object.assign({}, vars, { name: r.name, answer: L.opts[r.answer] }));
      window.open("https://wa.me/" + wa + "?text=" + encodeURIComponent(txt), "_blank");
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var r = collect(); if (!r) return;
      if (!hasScript) { if (wa) openWA(r); save(r); done(r.answer); return; } // екеуі де бос — демо режимі
      var btn = $("#sendBtn"); btn.disabled = true; btn.textContent = L.sending;
      var body = new URLSearchParams({
        toy: (cfg["есімдер"] || "") + " · " + (cfg["той_түрі"] || "") + " · " + (cfg["күні"] || ""),
        name: r.name, answer: T.kk.opts[r.answer], guests: String([1, 2, 0][r.answer]), lang: lang, page: location.href
      });
      fetch(cfg["google_script_url"].trim(), { method: "POST", mode: "no-cors", body: body })
        .then(function () { save(r); done(r.answer); })
        .catch(function () { err.textContent = L.err_send; })
        .then(function () { btn.disabled = false; btn.textContent = L.send; });
    });
    var waBtn = $("#waBtn");
    if (waBtn) waBtn.addEventListener("click", function () {
      var r = collect(); if (!r) return; openWA(r); save(r); done(r.answer);
    });
    $("#againBtn").addEventListener("click", function () { card.classList.remove("sent"); try { localStorage.removeItem(key); } catch (e) {} });
  }

  function waIcon() {
    return '<svg class="wa-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1-1.3-.6-2.3-1.5-3-2.7-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3 1 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.4-.3z"/></svg>';
  }
})();
