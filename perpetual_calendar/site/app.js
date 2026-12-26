/* Perpetual Calendar · Dual-Hemisphere Synchronized Client */
(() => {
  "use strict";

  const MS_PER_DAY = 86400000;
  const LEAP_DAY_OFFSET = 182;
  const REGULAR_DAYS = 364;
  const STORAGE_KEY = "perpetual_calendar_hemisphere";
  const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const MONTHS_LONG = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];
  const WEEKDAYS_SHORT = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  const WEEKDAYS_LONG = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

  const bootstrapEl = document.getElementById("almanac-bootstrap");
  if (!bootstrapEl) return;
  const DATA = JSON.parse(bootstrapEl.textContent || "{}");
  const DAY_MAP = Object.fromEntries(DATA.daysOfWeek.map((d) => [d.number, d]));

  function getHemiData(hemi) {
    return DATA.hemispheres[hemi] || DATA.hemispheres.south;
  }

  function getSeasonMap(hemi) {
    return Object.fromEntries(getHemiData(hemi).seasons.map((s) => [s.id, s]));
  }

  function getWeekMap(hemi) {
    return Object.fromEntries(getHemiData(hemi).weeks.map((w) => [w.weekOfYear, w]));
  }

  function isGregorianLeap(gy) {
    return (gy % 4 === 0 && gy % 100 !== 0) || (gy % 400 === 0);
  }

  function makeUtcDate(y, m, d) {
    return new Date(Date.UTC(y, m - 1, d));
  }

  function formatIso(dt) {
    const y = dt.getUTCFullYear();
    const m = String(dt.getUTCMonth() + 1).padStart(2, "0");
    const d = String(dt.getUTCDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function parseIso(iso) {
    const [y, m, d] = iso.split("-").map(Number);
    return makeUtcDate(y, m, d);
  }

  function formatLongGregorian(iso) {
    const dt = parseIso(iso);
    return `${WEEKDAYS_LONG[dt.getUTCDay()]}, ${MONTHS_LONG[dt.getUTCMonth()]} ${dt.getUTCDate()}, ${dt.getUTCFullYear()}`;
  }

  function formatShortGregorian(iso) {
    const dt = parseIso(iso);
    return `${MONTHS_SHORT[dt.getUTCMonth()]} ${dt.getUTCDate()}`;
  }

  function getLocalTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function resolveInitialHemisphere() {
    try {
      const params = new URLSearchParams(window.location.search);
      const q = (params.get("hemisphere") || "").toLowerCase();
      if (q === "south" || q === "north") return q;
    } catch (_err) {
      // Ignore query errors on restricted origins
    }
    try {
      const saved = (window.localStorage.getItem(STORAGE_KEY) || "").toLowerCase();
      if (saved === "south" || saved === "north") return saved;
    } catch (_err) {
      // Ignore storage errors on file:// or private mode
    }
    return DATA.defaultHemisphere === "north" ? "north" : "south";
  }

  function gregorianToPerpetual(iso, hemi) {
    const hData = getHemiData(hemi);
    const weekMap = getWeekMap(hemi);
    const isSouth = hemi === "south";

    const dt = parseIso(iso);
    const gy = dt.getUTCFullYear();
    const gm = dt.getUTCMonth() + 1;
    const gd = dt.getUTCDate();
    const sept21 = makeUtcDate(gy, 9, 21);
    const cycleStartGy = dt >= sept21 ? gy : gy - 1;
    const perpetualYear = cycleStartGy - 2025;
    const cycleStart = makeUtcDate(cycleStartGy, 9, 21);
    const isLeapYear = isGregorianLeap(cycleStartGy + 1);
    const offset = Math.round((dt.getTime() - cycleStart.getTime()) / MS_PER_DAY);
    const dayOfYear = offset + 1;
    const gregorianWeekday = WEEKDAYS_LONG[dt.getUTCDay()];

    if (isLeapYear && offset === LEAP_DAY_OFFSET) {
      const f = hData.festiveDays.leap_day;
      return {
        gregorian: iso,
        gregorianWeekday,
        hemisphere: hemi,
        year: perpetualYear,
        isLeapYear: true,
        dayOfYear,
        isFestive: true,
        festiveKind: "leap_day",
        dayName: f.name,
        dayNumber: null,
        seasonId: null,
        weekOfYear: null,
        weekOfSeason: null,
        isBalanceWeek: false,
        iconStem: f.iconStem,
        marker: isSouth ? "Autumn Equinox · Leap Festive Day" : "Spring Equinox · Leap Festive Day",
      };
    }

    const yearDayOffset = REGULAR_DAYS + (isLeapYear ? 1 : 0);
    if (offset === yearDayOffset) {
      const f = hData.festiveDays.year_day;
      return {
        gregorian: iso,
        gregorianWeekday,
        hemisphere: hemi,
        year: perpetualYear,
        isLeapYear,
        dayOfYear,
        isFestive: true,
        festiveKind: "year_day",
        dayName: f.name,
        dayNumber: null,
        seasonId: null,
        weekOfYear: null,
        weekOfSeason: null,
        isBalanceWeek: false,
        iconStem: f.iconStem,
        marker: isSouth ? "Eve of Spring · Day of Time" : "Eve of Autumn · Day of Time",
      };
    }

    const regularIndex = isLeapYear && offset > LEAP_DAY_OFFSET ? offset - 1 : offset;
    const weekOfYear = Math.floor(regularIndex / 7) + 1;
    const dayNumber = (regularIndex % 7) + 1;
    const seasonIndex = Math.floor((weekOfYear - 1) / 13);
    const weekOfSeason = ((weekOfYear - 1) % 13) + 1;
    const season = hData.seasons[seasonIndex];
    const weekSpec = weekMap[weekOfYear];
    const daySpec = DAY_MAP[dayNumber];

    let marker = null;
    if (gm === 9 && gd === 21) marker = isSouth ? "Spring Equinox · New Year" : "Autumn Equinox · New Year";
    else if (gm === 12 && gd === 21) marker = isSouth ? "Summer Solstice" : "Winter Solstice";
    else if (gm === 3 && gd === 22) marker = isSouth ? "Autumn Equinox" : "Spring Equinox";
    else if (gm === 6 && gd === 21) marker = isSouth ? "Winter Solstice" : "Summer Solstice";

    return {
      gregorian: iso,
      gregorianWeekday,
      hemisphere: hemi,
      year: perpetualYear,
      isLeapYear,
      dayOfYear,
      isFestive: false,
      festiveKind: null,
      dayName: daySpec.name,
      dayNumber,
      seasonId: season.id,
      weekOfYear,
      weekOfSeason,
      isBalanceWeek: weekSpec.isBalanceWeek,
      iconStem: weekSpec.iconStem,
      marker,
    };
  }

  function getYearSchedule(perpetualYear, hemi) {
    const hData = getHemiData(hemi);
    const cached = hData.precomputedYears[String(perpetualYear)];
    if (cached) return cached;

    const startGy = 2025 + perpetualYear;
    const startDt = makeUtcDate(startGy, 9, 21);
    const endDt = makeUtcDate(startGy + 1, 9, 20);
    const isLeapYear = isGregorianLeap(startGy + 1);
    const totalDays = isLeapYear ? 366 : 365;

    const daysByWeek = new Map();
    for (let w = 1; w <= 52; w++) daysByWeek.set(w, []);
    let leapFestiveDay = null;
    let yearFestiveDay = null;

    for (let i = 0; i < totalDays; i++) {
      const dt = new Date(startDt.getTime() + i * MS_PER_DAY);
      const entry = gregorianToPerpetual(formatIso(dt), hemi);
      if (entry.isFestive) {
        if (entry.festiveKind === "leap_day") leapFestiveDay = entry;
        else yearFestiveDay = entry;
      } else {
        daysByWeek.get(entry.weekOfYear).push(entry);
      }
    }

    const schedule = {
      year: perpetualYear,
      hemisphere: hemi,
      isLeapYear,
      startDate: formatIso(startDt),
      endDate: formatIso(endDt),
      leapFestiveDay,
      yearFestiveDay,
      seasons: hData.seasons.map((s) => ({
        seasonId: s.id,
        weeks: Array.from({ length: 13 }, (_, idx) => {
          const wNum = s.weekStart + idx;
          return { weekOfYear: wNum, days: daysByWeek.get(wNum) };
        }),
      })),
    };
    hData.precomputedYears[String(perpetualYear)] = schedule;
    return schedule;
  }

  // Application State
  const todayIso = getLocalTodayIso();
  const initialHemisphere = resolveInitialHemisphere();
  const todayPerpetual = gregorianToPerpetual(todayIso, initialHemisphere);
  const state = {
    hemisphere: initialHemisphere,
    activeTab: "calendar",
    selectedIso: todayIso,
    activeYear: todayPerpetual.year >= 1 && todayPerpetual.year <= 20 ? todayPerpetual.year : DATA.defaultYear,
    atlasFilter: "all",
    atlasQuery: "",
  };

  function renderHeaderHemisphere() {
    const hData = getHemiData(state.hemisphere);
    document.getElementById("brand-sub").textContent = `${hData.displayName} · 52 Weeks + Festive Days`;
    document.getElementById("brand-mark").src = `assets/${state.hemisphere}/icons/week_01.svg`;
    document.getElementById("footer-hemi-note").textContent =
      `Perpetual Calendar · ${hData.displayName} · Global Epoch: Monday, September 21, 2026`;
    document.querySelectorAll("[data-hemisphere]").forEach((btn) => {
      const active = btn.dataset.hemisphere === state.hemisphere;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", String(active));
    });
  }

  function renderHero() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const p = gregorianToPerpetual(state.selectedIso, hemi);
    const hero = document.getElementById("hero-panel");
    const isToday = p.gregorian === todayIso;

    let accent = "#c69638";
    const iconSrc = `assets/${hemi}/icons/${p.iconStem}.svg`;
    const badges = [];
    let metaLine = "";
    let mottoLine = "";
    let balanceHtml = "";

    if (isToday) {
      badges.push('<span class="pill pill-gold">Today · Live Sync</span>');
    }
    badges.push(`<span class="pill">${hemi === "south" ? "Southern" : "Northern"} Hemisphere</span>`);
    badges.push(
      `<span class="pill">Year ${p.year}${p.isLeapYear ? " · Leap Year ★" : ""}</span>`
    );

    if (p.isFestive) {
      const f = hData.festiveDays[p.festiveKind];
      accent = p.festiveKind === "leap_day" ? "#7e2a53" : "#4a3d6b";
      badges.push(
        `<span class="pill ${p.festiveKind === "leap_day" ? "pill-leap" : "pill-festive"}">${f.symbol} ${f.subtitle}</span>`
      );
      metaLine = `Outside the 52-week cycle · Day ${p.dayOfYear} of ${p.isLeapYear ? 366 : 365}`;
      mottoLine = f.motto;
    } else {
      const season = seasonMap[p.seasonId];
      const week = weekMap[p.weekOfYear];
      const daySpec = DAY_MAP[p.dayNumber];
      accent = season.palette.primary;
      badges.push(
        `<span class="pill" style="background:${season.palette.softBg};color:${season.palette.primary};border-color:${season.palette.gold};">${season.name} · Week ${p.weekOfSeason} of 13</span>`
      );
      if (p.isBalanceWeek) {
        badges.push('<span class="pill pill-gold">★ Balance &amp; Rest Week</span>');
        balanceHtml = `
          <div class="balance-note">
            <strong>Week 13 Focus · ${daySpec.balanceFocus}:</strong> ${daySpec.balancePrompt}
          </div>
        `;
      }
      metaLine = `Week ${p.weekOfYear} of 52 — <strong>${week.title}</strong> · Day ${p.dayNumber} of 7 (${daySpec.element})`;
      mottoLine = `“${week.motto}”`;
    }

    if (p.marker) {
      badges.push(`<span class="pill pill-gold">✦ ${p.marker}</span>`);
    }

    hero.style.setProperty("--hero-accent", accent);
    document.getElementById("hero-icon").src = iconSrc;
    document.getElementById("hero-icon").alt = p.dayName;
    document.getElementById("hero-badges").innerHTML = badges.join("");
    document.getElementById("hero-day").textContent = p.dayName;
    document.getElementById("hero-meta").innerHTML = metaLine;
    document.getElementById("hero-motto").textContent = mottoLine;
    document.getElementById("hero-western").innerHTML = `
      <span>Western Calendar: <strong>${formatLongGregorian(p.gregorian)}</strong> (${p.gregorian})</span>
      <span>· Day ${p.dayOfYear} of ${p.isLeapYear ? 366 : 365}</span>
    `;
    document.getElementById("hero-balance-slot").innerHTML = balanceHtml;
    document.getElementById("date-picker").value = p.gregorian;
  }

  function renderYearToolbar(sched) {
    const hData = getHemiData(state.hemisphere);
    document.getElementById("year-heading").innerHTML =
      `Perpetual Year ${sched.year} ${sched.isLeapYear ? '<span class="pill pill-leap" style="vertical-align:middle;margin-left:6px;">★ Leap Year · 2 Festive Days</span>' : '<span class="pill" style="vertical-align:middle;margin-left:6px;">Common Year · 1 Festive Day</span>'}`;
    document.getElementById("year-span").textContent =
      `${formatLongGregorian(sched.startDate)}  —  ${formatLongGregorian(sched.endDate)} · ${hData.displayName}`;

    const pills = hData.seasons.map(
      (s) => `<a class="season-pill" href="#season-${s.id}" style="color:${s.palette.primary};background:${s.palette.softBg};">${s.name}</a>`
    );
    if (sched.leapFestiveDay) {
      pills.push('<a class="season-pill" href="#festive-leap" style="background:#461c5c;color:#fce2a6;border-color:#c69638;">✵ Leap Day (Mar 21)</a>');
    }
    pills.push('<a class="season-pill" href="#festive-year" style="background:#261b3a;color:#f8dfa2;border-color:#c69638;">❂ Day of Time (Sep 20)</a>');
    document.getElementById("season-pills").innerHTML = pills.join("");
  }

  function renderFestiveBannerHtml(entry, idAttr) {
    const hData = getHemiData(state.hemisphere);
    const f = hData.festiveDays[entry.festiveKind];
    const isLeap = entry.festiveKind === "leap_day";
    const isSelected = entry.gregorian === state.selectedIso;
    const isToday = entry.gregorian === todayIso;
    return `
      <section id="${idAttr}" class="festive-banner ${isLeap ? "leap-banner" : ""} ${isSelected ? "is-selected" : ""}"
               data-select-iso="${entry.gregorian}" role="button" tabindex="0">
        <div class="festive-left">
          <img class="festive-icon" src="${f.iconSvg}" alt="${f.name}" />
          <div>
            <span class="pill ${isLeap ? "pill-leap" : "pill-festive"}" style="margin-bottom:6px;">
              ${f.symbol} ${f.subtitle}${isToday ? " · TODAY" : ""}
            </span>
            <h3>${f.name}</h3>
            <p>${f.motto}</p>
          </div>
        </div>
        <div class="festive-date-box">
          <strong>${formatLongGregorian(entry.gregorian)}</strong>
          <span>Day ${entry.dayOfYear} of Year ${entry.year} · Outside 7-day week</span>
        </div>
      </section>
    `;
  }

  function renderCalendarView() {
    const hemi = state.hemisphere;
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const sched = getYearSchedule(state.activeYear, hemi);
    renderYearToolbar(sched);

    const dayHeaders = DATA.daysOfWeek
      .map(
        (d) => `
        <th>
          <span class="day-header-symbol">${d.symbol}</span>
          ${d.shortName}
        </th>`
      )
      .join("");

    const chunks = [];
    sched.seasons.forEach((seasonSched, quarterIdx) => {
      const s = seasonMap[seasonSched.seasonId];
      const rows = seasonSched.weeks
        .map((wk) => {
          const wSpec = weekMap[wk.weekOfYear];
          const firstIso = wk.days[0].gregorian;
          const lastIso = wk.days[wk.days.length - 1].gregorian;
          const dayCells = wk.days
            .map((d) => {
              const dt = parseIso(d.gregorian);
              const wdShort = WEEKDAYS_SHORT[dt.getUTCDay()];
              const isToday = d.gregorian === todayIso;
              const isSelected = d.gregorian === state.selectedIso;
              const showMonth = dt.getUTCDate() === 1 || d.dayNumber === 1;
              const dateText = showMonth
                ? `${MONTHS_SHORT[dt.getUTCMonth()]} ${dt.getUTCDate()}`
                : String(dt.getUTCDate());
              const daySpec = DAY_MAP[d.dayNumber];
              const markerTag = d.marker
                ? `<span class="day-marker">✦ ${d.marker.split(" · ")[0]}</span>`
                : "";
              const focusTag = wSpec.isBalanceWeek
                ? `<span class="day-focus">${daySpec.balanceFocus}</span>`
                : "";
              const todayTag = isToday ? '<span class="today-dot">TODAY</span>' : "";

              return `
                <td class="day-cell">
                  <button type="button" class="day-btn ${isToday ? "is-today" : ""} ${isSelected ? "is-selected" : ""}"
                          data-select-iso="${d.gregorian}"
                          title="${d.dayName} · ${formatLongGregorian(d.gregorian)}">
                    ${todayTag}
                    <span class="day-greg">${dateText}</span>
                    <span class="day-wd">${wdShort}</span>
                    ${markerTag}
                    ${focusTag}
                  </button>
                </td>
              `;
            })
            .join("");

          return `
            <tr class="${wSpec.isBalanceWeek ? "balance-row" : ""}">
              <td class="week-cell">
                <button type="button" class="week-cell-btn" data-open-week="${wSpec.weekOfYear}">
                  <img class="week-thumb" src="${wSpec.iconSvg}" alt="${wSpec.title}" loading="lazy" />
                  <div>
                    <span class="week-label-main">${wSpec.title}</span>
                    <span class="week-label-sub">W${String(wSpec.weekOfYear).padStart(2, "0")} · ${s.name} W${wSpec.weekOfSeason} · ${formatShortGregorian(firstIso)}–${formatShortGregorian(lastIso)}</span>
                    ${wSpec.isBalanceWeek ? '<span class="balance-tag">★ Balance &amp; Rest</span>' : ""}
                  </div>
                </button>
              </td>
              ${dayCells}
            </tr>
          `;
        })
        .join("");

      chunks.push(`
        <article id="season-${s.id}" class="season-card"
                 style="--season-primary:${s.palette.primary};--season-soft:${s.palette.softBg};">
          <div class="season-header">
            <div class="season-title-group">
              <h2>${s.name} · Weeks ${s.weekStart}–${s.weekEnd}</h2>
              <p>${s.hemisphereLabel} · ${s.astronomicalArc} · ${s.tagline}</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btn" data-open-poster="${s.id}">View ${s.name} Poster</button>
            </div>
          </div>
          <div class="season-table-wrap">
            <table class="cal-table">
              <thead>
                <tr>
                  <th class="week-col">Week &amp; Icon</th>
                  ${dayHeaders}
                </tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </div>
        </article>
      `);

      // Leap Festive Day always sits between Quarter II (index 1) and Quarter III (index 2)
      if (quarterIdx === 1 && sched.leapFestiveDay) {
        chunks.push(renderFestiveBannerHtml(sched.leapFestiveDay, "festive-leap"));
      }
    });

    chunks.push(renderFestiveBannerHtml(sched.yearFestiveDay, "festive-year"));
    document.getElementById("calendar-container").innerHTML = chunks.join("");
  }

  function renderPostersView() {
    const hData = getHemiData(state.hemisphere);
    const html = hData.seasons
      .map(
        (s) => `
        <article class="poster-card">
          <button type="button" class="poster-img-btn" data-open-poster="${s.id}" aria-label="Zoom ${s.name} Poster">
            <img src="${s.posterSvg}" alt="${s.hemisphereLabel} Composite Poster" loading="lazy" />
          </button>
          <div class="poster-body">
            <span class="pill" style="align-self:flex-start;background:${s.palette.softBg};color:${s.palette.primary};border-color:${s.palette.gold};">${s.hemisphereLabel}</span>
            <h3>${s.name} · Weeks ${s.weekStart}–${s.weekEnd}</h3>
            <p>${s.gregorianSpan} · ${s.tagline}</p>
            <div class="poster-actions">
              <button type="button" class="btn btn-primary" data-open-poster="${s.id}">Inspect Full Poster</button>
              <a class="btn" href="${s.posterSvg}" download="${state.hemisphere}_${s.id}.svg">Download SVG</a>
              ${s.posterPng ? `<a class="btn" href="${s.posterPng}" download="${state.hemisphere}_${s.id}.png">Download PNG</a>` : ""}
            </div>
          </div>
        </article>
      `
      )
      .join("");
    document.getElementById("posters-grid").innerHTML = html;
  }

  function renderAtlasView() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const seasonMap = getSeasonMap(hemi);
    const sched = getYearSchedule(state.activeYear, hemi);
    const weekDates = new Map();
    sched.seasons.forEach((ss) => {
      ss.weeks.forEach((wk) => {
        weekDates.set(
          wk.weekOfYear,
          `${formatShortGregorian(wk.days[0].gregorian)} – ${formatShortGregorian(wk.days[6].gregorian)}`
        );
      });
    });

    const query = state.atlasQuery.trim().toLowerCase();
    const cards = [];

    if (state.atlasFilter === "all" || state.atlasFilter === "festive") {
      [hData.festiveDays.year_day, hData.festiveDays.leap_day].forEach((f) => {
        const hay = `${f.name} ${f.subtitle} ${f.motto}`.toLowerCase();
        if (query && !hay.includes(query)) return;
        const dateNote =
          f.kind === "year_day"
            ? formatShortGregorian(sched.yearFestiveDay.gregorian)
            : sched.leapFestiveDay
              ? formatShortGregorian(sched.leapFestiveDay.gregorian)
              : "Mar 21 (Leap Years)";
        cards.push(`
          <div class="atlas-card is-balance" data-open-festive="${f.kind}" role="button" tabindex="0">
            <img src="${f.iconSvg}" alt="${f.name}" loading="lazy" />
            <h4>${f.name}</h4>
            <div class="atlas-sub">${f.subtitle}</div>
            <div class="atlas-dates">${dateNote}</div>
          </div>
        `);
      });
    }

    hData.weeks.forEach((w) => {
      if (state.atlasFilter === "festive") return;
      if (state.atlasFilter === "balance" && !w.isBalanceWeek) return;
      if (
        ["spring", "summer", "autumn", "winter"].includes(state.atlasFilter) &&
        w.seasonId !== state.atlasFilter
      ) {
        return;
      }
      const s = seasonMap[w.seasonId];
      const hay = `week ${w.weekOfYear} ${w.title} ${w.motto} ${s.name}`.toLowerCase();
      if (query && !hay.includes(query)) return;

      cards.push(`
        <div class="atlas-card ${w.isBalanceWeek ? "is-balance" : ""}" data-open-week="${w.weekOfYear}" role="button" tabindex="0">
          <img src="${w.iconSvg}" alt="${w.title}" loading="lazy" />
          <h4>${w.title}</h4>
          <div class="atlas-sub">W${String(w.weekOfYear).padStart(2, "0")} · ${s.name} Week ${w.weekOfSeason}${w.isBalanceWeek ? " ★" : ""}</div>
          <div class="atlas-dates">${weekDates.get(w.weekOfYear)}</div>
        </div>
      `);
    });

    document.getElementById("atlas-grid").innerHTML =
      cards.join("") || '<p style="color:var(--ink-muted);">No matching icons found.</p>';
  }

  function renderGuideView() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const activeSeasonsList = hData.seasons
      .map(
        (s) =>
          `<li><strong>${s.name} (Weeks ${s.weekStart}–${s.weekEnd}):</strong> ${s.gregorianSpan} · <em>${s.astronomicalArc}</em></li>`
      )
      .join("");

    document.getElementById("guide-active-title").textContent =
      `Seasonal Alignment · ${hData.displayName}`;
    document.getElementById("guide-active-seasons").innerHTML = `
      ${activeSeasonsList}
      <li><strong>Leap Festive Day (Mar 21, leap years):</strong> ${hData.festiveDays.leap_day.subtitle}</li>
      <li><strong>Year Festive Day (Sep 20, every year):</strong> ${hData.festiveDays.year_day.subtitle}</li>
    `;

    const balanceRows = DATA.daysOfWeek
      .map(
        (d) => `
        <tr>
          <td><strong>${d.symbol} ${d.name}</strong></td>
          <td>${d.element}</td>
          <td><strong>${d.balanceFocus}</strong></td>
          <td>${d.balancePrompt}</td>
        </tr>
      `
      )
      .join("");
    document.getElementById("guide-balance-body").innerHTML = balanceRows;
  }

  function openModal(html, isPoster = false) {
    const box = document.getElementById("modal-box");
    box.className = isPoster ? "modal-box poster-modal" : "modal-box";
    document.getElementById("modal-content").innerHTML = html;
    document.getElementById("modal-backdrop").classList.add("open");
  }

  function closeModal() {
    document.getElementById("modal-backdrop").classList.remove("open");
  }

  function openWeekModal(weekNum) {
    const hemi = state.hemisphere;
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const w = weekMap[weekNum];
    const s = seasonMap[w.seasonId];
    const sched = getYearSchedule(state.activeYear, hemi);
    const seasonSched = sched.seasons.find((item) => item.seasonId === w.seasonId);
    const weekSched = seasonSched.weeks.find((item) => item.weekOfYear === weekNum);

    const daysList = weekSched.days
      .map((d) => {
        const daySpec = DAY_MAP[d.dayNumber];
        return `
          <li>
            <span><strong>${daySpec.symbol} ${d.dayName}</strong>${w.isBalanceWeek ? ` · <em>${daySpec.balanceFocus}</em>` : ""}</span>
            <span>${formatLongGregorian(d.gregorian)}</span>
          </li>
        `;
      })
      .join("");

    openModal(`
      <div class="modal-week-layout">
        <div style="text-align:center;">
          <img src="${w.iconSvg}" alt="${w.title}" style="width:190px;height:190px;" />
          <div style="display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap;">
            <a class="btn" href="${w.iconSvg}" download="${hemi}_${w.iconStem}.svg">SVG</a>
            ${w.iconPng ? `<a class="btn" href="${w.iconPng}" download="${hemi}_${w.iconStem}.png">PNG</a>` : ""}
          </div>
        </div>
        <div>
          <span class="pill" style="background:${s.palette.softBg};color:${s.palette.primary};border-color:${s.palette.gold};">
            ${s.hemisphereLabel} · Week ${w.weekOfSeason} of 13 · Week ${w.weekOfYear} of 52
          </span>
          ${w.isBalanceWeek ? '<span class="pill pill-gold" style="margin-left:6px;">★ Balance &amp; Rest</span>' : ""}
          <h2 style="font-family:var(--serif);margin:10px 0 4px;">${w.title}</h2>
          <p style="font-family:var(--serif);font-style:italic;color:var(--ink-muted);margin:0;">“${w.motto}”</p>
          <p style="font-size:0.84rem;color:var(--ink-muted);margin:10px 0 0;">Synchronized Western dates for Perpetual Year ${sched.year}:</p>
          <ul class="modal-week-days">${daysList}</ul>
        </div>
      </div>
    `);
  }

  function openFestiveModal(kind) {
    const hemi = state.hemisphere;
    const f = getHemiData(hemi).festiveDays[kind];
    openModal(`
      <div class="modal-week-layout">
        <div style="text-align:center;">
          <img src="${f.iconSvg}" alt="${f.name}" style="width:190px;height:190px;" />
          <div style="display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap;">
            <a class="btn" href="${f.iconSvg}" download="${hemi}_${f.iconStem}.svg">SVG</a>
            ${f.iconPng ? `<a class="btn" href="${f.iconPng}" download="${hemi}_${f.iconStem}.png">PNG</a>` : ""}
          </div>
        </div>
        <div>
          <span class="pill ${kind === "leap_day" ? "pill-leap" : "pill-festive"}">${f.symbol} ${f.subtitle}</span>
          <h2 style="font-family:var(--serif);margin:10px 0 6px;">${f.name}</h2>
          <p style="font-family:var(--serif);font-style:italic;color:var(--ink-muted);margin:0 0 12px;">“${f.motto}”</p>
          <p style="font-size:0.92rem;color:var(--ink);"><strong>Placement:</strong> ${f.positionDescription}</p>
          <p style="font-size:0.9rem;color:var(--ink-muted);">Festive Days stand outside the 7-day perpetual week so that both hemispheres stay synchronized worldwide while locking all four seasons to fixed solar dates.</p>
        </div>
      </div>
    `);
  }

  function openPosterModal(seasonId) {
    const hemi = state.hemisphere;
    const s = getSeasonMap(hemi)[seasonId];
    openModal(
      `
      <h2 style="font-family:var(--serif);margin:0 0 6px;color:${s.palette.primary};">${s.name} · Composite Season Wheel</h2>
      <p style="margin:0 0 14px;color:var(--ink-muted);font-size:0.9rem;">${s.hemisphereLabel} · ${s.gregorianSpan} · ${s.astronomicalArc}</p>
      <img src="${s.posterSvg}" alt="${s.hemisphereLabel} Poster" style="width:100%;max-width:760px;height:auto;border-radius:12px;border:1px solid var(--border);" />
      <div style="display:flex;gap:10px;justify-content:center;margin-top:14px;flex-wrap:wrap;">
        <a class="btn btn-primary" href="${s.posterSvg}" download="${hemi}_${s.id}.svg">Download Vector SVG</a>
        ${s.posterPng ? `<a class="btn" href="${s.posterPng}" download="${hemi}_${s.id}.png">Download High-Res PNG</a>` : ""}
      </div>
      `,
      true
    );
  }

  function renderAll() {
    renderHeaderHemisphere();
    renderHero();
    renderCalendarView();
    renderPostersView();
    renderAtlasView();
    renderGuideView();
  }

  function setHemisphere(hemi) {
    if (hemi !== "south" && hemi !== "north") return;
    if (state.hemisphere === hemi) return;
    state.hemisphere = hemi;
    try {
      window.localStorage.setItem(STORAGE_KEY, hemi);
    } catch (_err) {
      // Ignore storage errors
    }
    try {
      const url = new URL(window.location.href);
      url.searchParams.set("hemisphere", hemi);
      window.history.replaceState({}, "", url.toString());
    } catch (_err) {
      // Ignore history API errors on file:// origins
    }
    renderAll();
  }

  function selectIsoDate(iso) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(iso)) return;
    state.selectedIso = iso;
    const p = gregorianToPerpetual(iso, state.hemisphere);
    state.activeYear = p.year;
    renderHero();
    renderCalendarView();
    renderAtlasView();
  }

  function setTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabName);
    });
    document.querySelectorAll(".view-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `view-${tabName}`);
    });
  }

  // Event Wiring
  document.addEventListener("click", (evt) => {
    const hemiBtn = evt.target.closest("[data-hemisphere]");
    if (hemiBtn) {
      setHemisphere(hemiBtn.dataset.hemisphere);
      return;
    }

    const tabBtn = evt.target.closest(".tab-btn");
    if (tabBtn) {
      setTab(tabBtn.dataset.tab);
      return;
    }

    const selectEl = evt.target.closest("[data-select-iso]");
    if (selectEl) {
      selectIsoDate(selectEl.dataset.selectIso);
      return;
    }

    const weekEl = evt.target.closest("[data-open-week]");
    if (weekEl) {
      openWeekModal(Number(weekEl.dataset.openWeek));
      return;
    }

    const festiveEl = evt.target.closest("[data-open-festive]");
    if (festiveEl) {
      openFestiveModal(festiveEl.dataset.openFestive);
      return;
    }

    const posterEl = evt.target.closest("[data-open-poster]");
    if (posterEl) {
      openPosterModal(posterEl.dataset.openPoster);
      return;
    }

    const filterBtn = evt.target.closest("[data-atlas-filter]");
    if (filterBtn) {
      state.atlasFilter = filterBtn.dataset.atlasFilter;
      document.querySelectorAll("[data-atlas-filter]").forEach((btn) => {
        btn.classList.toggle("btn-primary", btn.dataset.atlasFilter === state.atlasFilter);
      });
      renderAtlasView();
      return;
    }

    if (evt.target.id === "modal-backdrop" || evt.target.closest("#modal-close")) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (evt) => {
    if (evt.key === "Escape") closeModal();
  });

  document.getElementById("date-picker").addEventListener("change", (evt) => {
    if (evt.target.value) selectIsoDate(evt.target.value);
  });

  document.getElementById("btn-today").addEventListener("click", () => {
    selectIsoDate(todayIso);
  });

  document.getElementById("btn-prev-year").addEventListener("click", () => {
    state.activeYear -= 1;
    renderCalendarView();
    renderAtlasView();
  });

  document.getElementById("btn-next-year").addEventListener("click", () => {
    state.activeYear += 1;
    renderCalendarView();
    renderAtlasView();
  });

  document.getElementById("atlas-search").addEventListener("input", (evt) => {
    state.atlasQuery = evt.target.value;
    renderAtlasView();
  });

  // Initial render
  renderAll();
})();
