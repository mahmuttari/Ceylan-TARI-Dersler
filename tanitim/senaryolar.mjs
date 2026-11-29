// Her oyun için tanıtım videosu senaryosu. Sözleşme:
//   SENARYO[id] = { adres?: 'oyunlar/<id>.html', hazirla?: async page => {}, oyna: async (page, ms) => {} }
// hazirla: kayıt başlamadan (başlat düğmesi, ayar). oyna: ms süre boyunca görsel olarak güzel, DOĞRU oynanan bir bölüm.
// Sayfa 1280x720 CSS piksel. Kayıt tanitim/kaydet.mjs ile yapılır.
export const SENARYO = {};

// Hece Balonları: oyunun sınama kancasıyla (window.__oyun) doğru balonları hedefleyerek oynar.
SENARYO['hece-balon'] = {
  hazirla: async p => { await p.click('#baslaBtn'); await p.waitForFunction(() => __oyun.durum.oge, null, { timeout: 20000 }); await p.waitForTimeout(800); },
  oyna: async (p, ms) => {
    const t0 = Date.now(); const kr = await p.evaluate(() => { const r = document.getElementById('cv').getBoundingClientRect(); return { x: r.left, y: r.top }; });
    while (Date.now() - t0 < ms - 1500) {
      const d = await p.evaluate(() => __oyun.durum);
      if (d.kilit || !d.oge) { await p.waitForTimeout(150); continue; }
      const ihtiyac = d.oge.heceler[d.hi];
      const bl = await p.evaluate(() => __oyun.balonlar()); const h = bl.filter(x => x.hece === ihtiyac && x.y > 60).sort((a, c) => c.y - a.y)[0];
      if (!h) { await p.waitForTimeout(200); continue; }
      await p.mouse.move(kr.x + h.x, kr.y + h.y); await p.mouse.down();
      await p.waitForFunction(() => __oyun.donus().donus <= 0.02, null, { timeout: 3000 }).catch(() => {}); await p.waitForTimeout(250);
      const o = await p.evaluate(() => __oyun.olcu());
      const b1 = (await p.evaluate(() => __oyun.balonlar())).find(x => x.hece === ihtiyac && Math.abs(x.ilerleme - h.ilerleme) < .05) || h;
      let tx = b1.x, ty = b1.y + 8;
      await p.mouse.move(kr.x + tx, kr.y + ty, { steps: 4 }); await p.mouse.up();
      await p.waitForTimeout(Math.hypot(tx - o.fx, ty - o.fy) / o.hiz * 1000 + 700);
    }
  },
};

// ---------- ortak yardımcılar ----------
const bekle = (p, ms) => p.waitForTimeout(ms);
// öğenin ortasına yumuşak fare hareketiyle gidip tıklar
async function dokun(p, loc, steps = 14) {
  const r = await loc.boundingBox(); if (!r) return false;
  const x = r.x + r.width / 2, y = r.y + r.height / 2;
  await p.mouse.move(x, y, { steps }); await p.mouse.down(); await bekle(p, 60); await p.mouse.up();
  return true;
}

// ANETİL: kelime modu. Resmi gösterir, doğru yazılmış kelimeyi (data-dogru) seçer.
// Ses motoru beklemeleri oyunu yavaşlattığı için sayfa AudioContext'siz yeniden yüklenir (oyun dosyası değişmez).
SENARYO['anetil'] = {
  hazirla: async p => {
    await p.addInitScript(() => { try { delete window.AudioContext; delete window.webkitAudioContext; window.AudioContext = undefined; window.webkitAudioContext = undefined; } catch (e) {} });
    await p.reload(); await bekle(p, 1000);
    await p.click('.mod-kart[data-mod="kelime"]');
    await p.waitForSelector('#oyun.aktif #secenekler .secenek', { timeout: 10000 });
    await bekle(p, 700);
  },
  oyna: async (p, ms) => {
    const t0 = Date.now(); await p.mouse.move(640, 700);
    while (Date.now() - t0 < ms - 2200) {
      await bekle(p, 900);                                  // resme bakar
      const dogru = p.locator('#secenekler .secenek[data-dogru="1"]:not(.dogru)');
      if (!(await dogru.count())) { await bekle(p, 150); continue; }
      const metin = await dogru.textContent();
      await dokun(p, dogru, 18);
      // sıradaki soru gelene kadar bekle (doğru düğmesi değişir)
      await p.waitForFunction(m => { const b = document.querySelector('#secenekler .secenek[data-dogru="1"]'); return b && !b.classList.contains('dogru') && (b.textContent !== m || true) && !document.querySelector('#secenekler .secenek.dogru'); }, metin, { timeout: 4000 }).catch(() => {});
    }
  },
};

// A HARFİ: tahtadaki tek A/a kartına dokunur; her doğru harften sonra kartlar karışır.
SENARYO['a-harfi'] = {
  hazirla: async p => {
    await p.click('.start-btn'); await bekle(p, 300);
    await p.evaluate(() => { if (soundOn) toggleSound(); });  // oyun sesi kapalı
    await bekle(p, 500);
  },
  oyna: async (p, ms) => {
    const t0 = Date.now(); await p.mouse.move(640, 650);
    while (Date.now() - t0 < ms - 900) {
      await bekle(p, 380);                                  // gözüyle arar
      const h = p.locator('#board .letter:not(.good)').filter({ hasText: /^[Aa]$/ }).first();
      if (!(await h.count())) { await bekle(p, 100); continue; }
      await dokun(p, h, 10);
      await bekle(p, 260);                                  // yeşil parlama + karışma
    }
  },
};

// N HARFİ: akvaryum. Balıkların harf ve konumu tuvale yazılan harflerden (fillText) okunur; yalnız N/n balığı seçilir.
// Kanca balığa inip bırakılınca takılır. Ürküp kaçma ve kurtulma olasılıkları videoda başarısız deneme
// çıkmasın diye yalnız olta tutulurken Math.random kaydırılarak devre dışı bırakılır.
SENARYO['n-harfi'] = {
  hazirla: async p => {
    await p.evaluate(() => {
      const HARF = new Set(['N', 'n', 'M', 'm', 'U', 'u', 'H', 'h', 'V', 'Z']);
      const asil = CanvasRenderingContext2D.prototype.fillText; let tampon = [];
      CanvasRenderingContext2D.prototype.fillText = function (t, x, y, ...r) {
        if (this.canvas.id === 'game' && HARF.has(t) && /^900 /.test(this.font)) tampon.push({ l: t, x, y, fs: parseFloat(this.font.split(' ')[1]) });
        return asil.call(this, t, x, y, ...r);
      };
      window.__onceki = []; window.__simdi = []; window.__ts = performance.now(); window.__dt = 1 / 60;
      const dongu = ts => { window.__onceki = window.__simdi; window.__simdi = tampon; tampon = []; window.__dt = Math.max(1e-3, (ts - window.__ts) / 1000); window.__ts = ts; requestAnimationFrame(dongu); };
      requestAnimationFrame(dongu);
      const R = Math.random; window.__hile = false; Math.random = function () { return window.__hile ? 0.5 + R() * 0.5 : R(); };
      // balıklar: konum + hız (önceki kareden en yakın aynı harf)
      window.__baliklar = () => window.__simdi.map(f => {
        let en = null, ed = 1e9; for (const g of window.__onceki) { if (g.l !== f.l) continue; const d = Math.hypot(g.x - f.x, g.y - f.y); if (d < ed) { ed = d; en = g; } }
        const vx = en && ed < 30 ? (f.x - en.x) / window.__dt : 0, vy = en && ed < 30 ? (f.y - en.y) / window.__dt : 0;
        const r = f.fs / 0.95, dir = vx >= 0 ? 1 : -1;
        return { l: f.l, x: f.x + dir * r * 0.2, y: f.y - (f.l === 'n' ? -f.fs * 0.06 : 0), vx, vy, r };
      });
    });
    await p.click('#startBtn'); await bekle(p, 300);
    await p.click('#sound');                                // oyun sesi kapalı
    await bekle(p, 900);
  },
  oyna: async (p, ms) => {
    const t0 = Date.now(); const W = 1280, H = 720, su = Math.round(H * 0.17);
    await p.mouse.move(W / 2, 200);
    const sec = async (onc) => {
      const b = await p.evaluate(() => window.__baliklar());
      const ad = b.filter(f => (f.l === 'N' || f.l === 'n') && Math.abs(f.vx) < 120 && f.y > su + 60 && f.y < H - 110)
        .map(f => ({ ...f, px: f.x + f.vx * 0.5 })).filter(f => f.px > 140 && f.px < W - 140);
      if (onc) { ad.forEach(f => f.d = Math.hypot(f.x - onc.x, f.y - onc.y)); return ad.sort((a, c) => a.d - c.d)[0]; }
      return ad.sort((a, c) => Math.abs(a.px - W / 2) - Math.abs(c.px - W / 2))[0];
    };
    while (Date.now() - t0 < ms - 2300) {
      let f = await sec(null);
      if (!f) { await bekle(p, 120); continue; }
      await p.mouse.move(f.px, f.y, { steps: 8 });
      f = (await sec(f)) || f;
      await p.evaluate(() => { window.__hile = true; });
      await p.mouse.move(f.x + f.vx * 0.12, f.y, { steps: 2 });
      await p.mouse.down();
      const tb = Date.now();
      while (Date.now() - tb < 650) {                       // kanca inerken balığı izle
        const g = await sec(f); if (g && g.d < 60) f = g; else { f.x += f.vx * 0.05; }
        await p.mouse.move(f.x + f.vx * 0.1, f.y + (f.vy || 0) * 0.1, { steps: 2 });
        await bekle(p, 30);
      }
      await p.mouse.up();
      await bekle(p, 80); await p.evaluate(() => { window.__hile = false; });
      await p.mouse.move(f.x, su + 40, { steps: 10 });      // olta balığı çekerken el yukarı
      await bekle(p, 1150);
    }
  },
};

// HECE (Sihirbazın Şapkası): öğretmen a, e, n, l, t harflerini seçer; sayı ve tek harf kapalı. Kartlar okunup geçilir.
SENARYO['hece'] = {
  hazirla: async p => {
    for (const h of ['e', 'l', 't']) await p.locator('#vowels .chip, #consonants .chip').filter({ hasText: new RegExp('^' + h + ' ') }).first().click();
    if (await p.isChecked('#optNums')) await p.click('#optNums');
    if (await p.isChecked('#optLetters')) await p.click('#optLetters');
    await p.click('#startBtn'); await bekle(p, 400);
    await p.click('#soundBtn');                             // oyun sesi kapalı
    await p.click('#mainBtn');                              // ilk kart şapkadan çıkar
    await bekle(p, 1300);
  },
  oyna: async (p, ms) => {
    const t0 = Date.now(); const btn = p.locator('#mainBtn');
    await p.mouse.move(900, 650);
    await bekle(p, 900);
    while (Date.now() - t0 < ms - 2400) {
      await dokun(p, btn, 16);                              // "Okudum, Sıradaki"
      await p.waitForFunction(() => !document.getElementById('mainBtn').textContent.includes('Çıkar') && document.getElementById('hece').style.opacity === '1', null, { timeout: 3000 }).catch(() => {});
      await bekle(p, 1100);                                 // kart okunacak kadar durur
    }
  },
};

// BALON (Sayıyı Vur): okun uçuşu oyunun kendi fiziğiyle (dims, arrowTip, launchSpeed, yerçekimi D*0.55, kare başına 4 alt adım)
// sayfada benzetilir; leyleklerin ilerideki konumuna göre hedef sayının balonunu ortadan geçen açı ve çekiş seçilir.
// Yoldaki başka bir balona önce değecek atışlar elenir.
SENARYO['balon'] = {
  hazirla: async p => {
    await p.click('.start-btn'); await bekle(p, 200);
    await p.evaluate(() => { if (soundOn) toggleSound(); });  // oyun sesi kapalı
    await p.evaluate(() => {
      window.__nisan = (gecikme, yakin) => {
        const d = dims(), g = d.D * 0.55, fdt = 1 / 60, h = fdt / 4;
        const canli = storks.filter(s => !s.popped);
        if (!canli.some(s => s.num === target)) return null;
        let en = null;
        const pA = yakin ? [yakin.p - 0.04, yakin.p, yakin.p + 0.04] : [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1];
        const t1 = yakin ? Math.max(AIM_MIN, yakin.th - 0.06) : AIM_MIN, t2 = yakin ? Math.min(0.1, yakin.th + 0.06) : 0.1;
        for (const p of pA) for (let th = t1; th <= t2; th += 0.006) {
          if (p > 1 || p < 0.13) continue;
          const tip = arrowTip(d, th, p), v = launchSpeed(d, p);
          let x = tip.x, y = tip.y, vx = Math.cos(th) * v, vy = Math.sin(th) * v, t = gecikme, bitti = false, enIyi = 9, ucus = 0;
          for (let f = 0; f < 150 && !bitti; f++) {
            t += fdt; const tm = time + t;
            for (let k = 0; k < 4 && !bitti; k++) {
              vy += g * h; x += vx * h; y += vy * h;
              for (const s of canli) {
                const bx = s.x - s.vx * t - 0.15 * d.u + Math.sin(tm * 1.25 + s.bp * 1.3) * 0.12 * d.u;
                const by = s.y - 3.3 * d.u + Math.sin(tm * 1.7 + s.bp) * 0.09 * d.u;
                const ex = (x - bx) / (0.88 * d.R), ey = (y - by) / d.R, e = ex * ex + ey * ey;
                if (s.num === target) { if (e < enIyi && bx < W - d.R && bx > d.R) { enIyi = e; ucus = t - gecikme; } if (e <= 1 && e > enIyi + 0.0) {} }
                else if (e <= 1.8) { bitti = true; enIyi = 9; break; }   // önce yanlış balona değer: ele
              }
              if (!bitti && (y >= groundAt(x, d) || x > W + 60 || x < -60 || y < -H * 0.7)) bitti = true;
            }
          }
          if (enIyi < 0.15 && (!en || enIyi + Math.abs(p - 0.75) * 0.3 < en.e + Math.abs(en.p - 0.75) * 0.3)) en = { th, p, e: enIyi, ucus };
        }
        if (!en) return null;
        const r = cv.getBoundingClientRect();
        return { ...en, cx: r.left, cy: r.top, bx: d.bx, by: d.by, pull: d.maxPull };
      };
    });
    await p.waitForFunction(() => !transition, null, { timeout: 8000 });   // açılış yönergesi kartı kapanana kadar
    await bekle(p, 300);
  },
  oyna: async (p, ms) => {
    // Not: bu tuvalde her fare adımı ~0,1 sn sürüyor; gecikme ölçülüp çözüme katılır.
    const t0 = Date.now();
    const ilk = await p.evaluate(() => { const r = cv.getBoundingClientRect(), d = dims(); return { x: r.left + d.bx + 230, y: r.top + d.by - 170 }; });
    let tb = Date.now(); await p.mouse.move(ilk.x, ilk.y, { steps: 4 }); let adim = Math.max(0.03, (Date.now() - tb) / 4000);
    while (Date.now() - t0 < ms - 1600) {
      const sim = await p.evaluate(() => ({ r: reload, hedef: target }));
      const DRAG = 5;
      let n = await p.evaluate(g => window.__nisan(g), 0.12 + adim * DRAG);
      if (!n || sim.r > 0) { await bekle(p, 120); continue; }
      const S = { x: n.cx + n.bx + 230, y: n.cy + n.by - 170 };
      const uc = q => { const dist = q.p * q.pull; return { x: S.x - Math.cos(q.th) * dist, y: S.y - Math.sin(q.th) * dist }; };
      await p.mouse.move(S.x, S.y, { steps: 1 }); await p.mouse.down();
      let e = uc(n); tb = Date.now(); await p.mouse.move(e.x, e.y, { steps: DRAG }); adim = (Date.now() - tb) / 1000 / DRAG;
      // bırakmadan hemen önce son düzeltme (yakın çevrede hızlı arama, olmazsa tam arama)
      const g2 = 0.05 + adim * 1.5;
      let n2 = await p.evaluate(([g, q]) => window.__nisan(g, q), [g2, { p: n.p, th: n.th }]);
      if (!n2) n2 = await p.evaluate(g => window.__nisan(g), g2 + 0.1);
      if (!n2) { await p.mouse.move(S.x, S.y, { steps: 1 }); await p.mouse.up(); continue; }   // atış yok: ok geri bırakılır
      n = n2; e = uc(n); await p.mouse.move(e.x, e.y, { steps: 1 });
      await p.mouse.up();
      await bekle(p, n.ucus * 1000 + 300);
      await p.waitForFunction(h => target !== h || finished, sim.hedef, { timeout: 1500 }).catch(() => {});
      await bekle(p, 200);
    }
  },
};
      const uc = q => { const dist = q.p * q.pull; return { x: S.x - Math.cos(q.th) * dist, y: S.y - Math.sin(q.th) * dist }; };
      await p.mouse.move(S.x, S.y, { steps: 8 }); await p.mouse.down();
      let e = uc(n); await p.mouse.move(e.x, e.y, { steps: 14 });
      const n2 = await p.evaluate(q => window.__nisan(0.06, q), { p: n.p, th: n.th });      // bırakmadan hemen önce son düzeltme
      if (n2) { n = n2; e = uc(n); await p.mouse.move(e.x, e.y, { steps: 2 }); }
      await p.mouse.up();
      await bekle(p, n.ucus * 1000 + 350);
      await p.waitForFunction(h => target !== h || finished, sim.hedef, { timeout: 1500 }).catch(() => {});
      await bekle(p, 250);
    }
  },
};
