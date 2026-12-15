// Carousel "2027 жылы оқырман жинаудың 7 нақты жолы" — 1080x1350 slides
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const P1 = 'file://' + path.join(__dirname, 'photo1.jpg');
const P2 = 'file://' + path.join(__dirname, 'photo2.jpg');
const out = path.join(__dirname, 'slides');
fs.mkdirSync(out, { recursive: true });

const tips = [
  ['Нақты аудиторияңды <em>анықта</em>', 'Кімге контент жасайтыныңды біл.'],
  ['Reels-ті қызықты тақырыппен <em>баста</em>', 'Алғашқы <b class="hl">3 секунд</b> маңызды!'],
  ['<em>Пайдалы</em> контент жаса', 'Адам сақтап, бөліскісі келетін ақпарат бер.'],
  ['Жеке тұлғаңды <em>көрсет</em>', 'Адамдар экспертке ғана емес, <b>адамға да</b> жазылады.'],
  ['Трендтерді өз нишаңа <em>бейімде</em>', ''],
  ['Жүйелі <em>жарияла</em>', 'Аптасына <b class="hl">3–5 сапалы Reels</b> түсір.'],
  ['Парақшаңа жазылуға <em>себеп бер</em>', 'Профиліңе кірген адам сенен не алатынын түсінсін.'],
];

const slides = [{ type: 'cover' }, ...tips.map((t, i) => ({ type: 'tip', n: i + 1, h: t[0], p: t[1] })), { type: 'cta' }];
const total = slides.length;
const pad = (n) => String(n).padStart(2, '0');

const css = `
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Playfair:ital,opsz,wght@1,5..1200,400;1,5..1200,500&display=block');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter',sans-serif;font-variant-numeric:lining-nums;color:#FFF;background:#1A0606;position:relative}
.bg{position:absolute;inset:0;background-size:cover;background-repeat:no-repeat}
.bg.soft{filter:blur(10px) saturate(1.05);transform:scale(1.08)}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(35,6,5,.80) 0%,rgba(45,8,6,.84) 50%,rgba(20,4,3,.93) 100%)}
.top{position:absolute;top:80px;left:90px;right:90px;display:flex;justify-content:space-between;font-family:'Oswald';font-weight:500;font-size:26px;letter-spacing:.14em;text-transform:uppercase;opacity:.7}
.bottom{position:absolute;bottom:80px;left:90px;right:90px;display:flex;justify-content:space-between;align-items:center;font-family:'Oswald';font-weight:500;font-size:26px;letter-spacing:.14em;text-transform:uppercase;opacity:.8}
.dots{display:flex;gap:10px}.dots i{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.35)}.dots i.on{background:#FAF3C2;width:30px;border-radius:5px}
.swipe{display:flex;align-items:center;gap:14px}
.arrow{width:50px;height:2px;background:#FFF;position:relative}.arrow::after{content:'';position:absolute;right:-1px;top:-6px;width:12px;height:12px;border-top:2px solid #FFF;border-right:2px solid #FFF;transform:rotate(45deg)}

.star{position:absolute;z-index:5}
em{font-family:'Playfair',serif;font-style:italic;font-weight:400;text-transform:none;color:#BDEEF6;letter-spacing:0}
.hl{color:#FAF3C2}
/* cover */
.cover .bg{background-image:url('${P1}');background-position:center 30%}
.cover .shade{background:linear-gradient(180deg,rgba(15,3,3,.55) 0%,rgba(15,3,3,.25) 40%,rgba(0,0,0,0) 60%)}
.cover .content{position:absolute;top:110px;left:60px;right:60px;text-align:center}
.cover .pre{font-family:'Playfair';font-style:italic;font-size:52px;color:#BDEEF6;margin-bottom:18px}
.cover h1{font-family:'Oswald';font-weight:700;font-size:92px;line-height:1.02;text-transform:uppercase;text-shadow:0 6px 30px rgba(0,0,0,.4)}
.cover .seven{display:flex;align-items:center;justify-content:center;gap:26px;margin-top:6px}
.cover .seven b{font-family:'Oswald';font-weight:700;font-size:250px;line-height:.9;color:#FAF3C2}
.cover .seven em{font-size:96px;line-height:1;text-align:left}
.cover .bottom{justify-content:center}
/* tip */
.tip .content{position:absolute;left:90px;right:90px;top:190px;bottom:180px;display:flex;flex-direction:column;justify-content:center}
.num{font-family:'Oswald';font-weight:700;font-size:360px;line-height:.82;color:#FAF3C2;display:flex;align-items:flex-end;gap:16px}
.num small{font-family:'Playfair';font-style:italic;font-weight:400;font-size:70px;color:rgba(189,238,246,.7);margin-bottom:22px}
.tip h2{font-family:'Oswald';font-weight:700;font-size:100px;line-height:1.02;text-transform:uppercase;margin-top:46px}
.tip h2 em{font-size:.92em}
.rule{width:120px;height:3px;background:#FAF3C2;margin:44px 0 34px}
.tip p{font-size:44px;line-height:1.42;color:rgba(255,255,255,.9)}
.tip p b{font-weight:700;color:#fff}
/* cta */
.cta .bg{background-image:url('${P2}');background-position:center 0%}
.cta .shade{background:linear-gradient(180deg,rgba(60,6,8,.55) 0%,rgba(60,6,8,.25) 30%,rgba(0,0,0,0) 45%,rgba(0,0,0,0) 80%,rgba(20,4,3,.55) 100%)}
.cta .content{position:absolute;top:66px;left:40px;right:40px;text-align:center}
.cta .pre{font-family:'Playfair';font-style:italic;font-size:42px;line-height:1.2;color:#BDEEF6}
.cta h2{font-family:'Oswald';font-weight:700;font-size:72px;line-height:1.02;text-transform:uppercase;margin-top:10px;white-space:nowrap;text-shadow:0 6px 30px rgba(0,0,0,.35)}
.cta .dm{display:inline-flex;align-items:center;gap:18px;margin-top:14px;font-family:'Oswald';font-weight:500;font-size:36px;letter-spacing:.04em;text-transform:uppercase}
.cta .dm b{font-weight:700;font-size:48px;background:#FAF3C2;color:#8E1416;padding:4px 26px 8px;border-radius:14px;letter-spacing:.02em}
`;

const STARS_COVER = `<svg class="star" style="left:120px;top:36px;width:64px;height:70px;transform:rotate(-12deg)" viewBox="0 0 24 24"><path fill="#FAF3C2" d="M12 1.5l3.1 6.9 7.4.7-5.6 5 1.6 7.4L12 17.7l-6.5 3.8 1.6-7.4-5.6-5 7.4-.7z"/></svg><svg class="star" style="left:930px;top:520px;width:54px;height:54px;transform:rotate(14deg)" viewBox="0 0 24 24"><path fill="#BDEEF6" d="M12 1.5l3.1 6.9 7.4.7-5.6 5 1.6 7.4L12 17.7l-6.5 3.8 1.6-7.4-5.6-5 7.4-.7z"/></svg><svg class="star" style="left:880px;top:120px;width:40px;height:40px;transform:rotate(8deg)" viewBox="0 0 24 24"><path fill="#FAF3C2" d="M12 1.5l3.1 6.9 7.4.7-5.6 5 1.6 7.4L12 17.7l-6.5 3.8 1.6-7.4-5.6-5 7.4-.7z"/></svg>`;
const STAR_TIP = `<svg class="star" style="left:250px;top:10px;width:62px;height:62px;transform:rotate(12deg)" viewBox="0 0 24 24"><path fill="#BDEEF6" d="M12 1.5l3.1 6.9 7.4.7-5.6 5 1.6 7.4L12 17.7l-6.5 3.8 1.6-7.4-5.6-5 7.4-.7z"/></svg><svg class="star" style="left:300px;top:90px;width:36px;height:36px;transform:rotate(-10deg)" viewBox="0 0 24 24"><path fill="#FAF3C2" d="M12 1.5l3.1 6.9 7.4.7-5.6 5 1.6 7.4L12 17.7l-6.5 3.8 1.6-7.4-5.6-5 7.4-.7z"/></svg>`;
const dots = (i) => `<div class="dots">${slides.map((_, k) => `<i class="${k === i ? 'on' : ''}"></i>`).join('')}</div>`;

function page(s, i) {
  let body;
  if (s.type === 'cover') {
    body = `<div class="bg"></div><div class="shade"></div>
      <div class="content">
        <div class="pre">Блогыңды өсіргің келсе</div>
        <h1>2027 жылы оқырман жинаудың</h1>
        <div class="seven" style="position:relative"><b>7</b><em>нақты<br>жолы</em></div>
      </div>
      ${STARS_COVER}<div class="bottom">${dots(i)}</div>`;
  } else if (s.type === 'tip') {
    const bg = s.n % 2 ? P1 : P2;
    body = `<div class="bg soft" style="background-image:url('${bg}');background-position:center ${s.n % 2 ? '70%' : '40%'}"></div><div class="shade"></div>
      <div class="top"><span>Оқырман жинау · 2027</span><span>${pad(i + 1)} / ${pad(total)}</span></div>
      <div class="content">
        <div class="num" style="position:relative">${s.n}<small>/ 7</small>${STAR_TIP}</div>
        <h2>${s.h}</h2>
        ${s.p ? `<div class="rule"></div><p>${s.p}</p>` : ''}
      </div>
      <div class="bottom"><span class="swipe">Әрі қарай <span class="arrow"></span></span>${dots(i)}</div>`;
  } else {
    body = `<div class="bg"></div><div class="shade"></div>
      <div class="content">
        <div class="pre">Ал 2027 жылы блогыңды<br>шынымен өсіргің келсе…</div>
        <h2>Менің жеке разборыма кел!</h2>
        <div class="dm">Direct-ке <b>«РАЗБОР»</b> деп жаз</div>
      </div>
      <div class="bottom" style="justify-content:center">${dots(i)}</div>`;
  }
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head><body class="${s.type}">${body}</body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const p = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (let i = 0; i < slides.length; i++) {
    const file = path.join(out, `slide-${pad(i + 1)}.html`);
    fs.writeFileSync(file, page(slides[i], i));
    await p.goto('file://' + file);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, `slide-${pad(i + 1)}.png`) });
    fs.unlinkSync(file);
  }
  await browser.close();
  console.log('done', slides.length);
})();
