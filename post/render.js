// Instagram carousel generator: 1080x1350 slides
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const photo = 'file://' + path.join(__dirname, 'photo.jpg');
const out = path.join(__dirname, 'slides');
fs.mkdirSync(out, { recursive: true });

const slides = [
  { type: 'cover' },
  {
    kicker: 'Бірінші қадам',
    html: `<h2>Жаңа продукт <span class="hl">жасамас едім</span></h2>
      <p>Неге? Өйткені оған <b>уақыт</b> керек.</p>
      <p>Мен өз аудиториямның <b>ең үлкен проблемасын</b> анықтап, сол мәселені шешетін <b>дайын өнімді</b> іздер едім.</p>`,
  },
  {
    kicker: 'Мысалы',
    html: `<p>Instagram жүргізетін қыздарға арналған <b>Cloud монтаж</b> немесе <b>видео монтаж</b> бойынша обучение.</p>
      <p>Сол бағытта эксперттерді тауып, оларға жазып, өнімдерінің бағасын сұрар едім.</p>
      <div class="chips"><span>8 000 ₸</span><span>20 000 ₸</span><span>50 000 ₸</span><span>100 000 ₸</span></div>`,
  },
  {
    kicker: 'Мен не істер едім?',
    html: `<p><b>Ең қолжетімді бағадағы</b>, сапасы аудиторияма сай өнімді таңдар едім.</p>
      <p>Сосын авторымен <span class="hl">перепродажа</span> жасауға келісіп, алғашқы <b>5–6 адамға</b> сол бағада ұсынып көрер едім.</p>`,
  },
  {
    kicker: 'Ең маңыздысы',
    html: `<h2>Дұрыс <span class="hl">прогрев!</span></h2>
      <p>Аудиторияға жай ғана өнім ұсыну емес:</p>
      <ol>
        <li>олардың <b>проблемасын</b> көрсету</li>
        <li><b>шешімін</b> түсіндіру</li>
        <li>неге <b>дәл қазір</b> осы өнім қажет екенін жеткізу</li>
      </ol>`,
  },
  {
    kicker: 'Енді қараңыз',
    html: `<div class="calc"><div class="row"><span>10 000 ₸ × 10 адам</span><strong>100 000 ₸</strong></div>
      <div class="row"><span>8 000 ₸ × 20 адам</span><strong>160 000 ₸</strong></div></div>
      <p>Яғни, өзіңіз нөлден продукт жасамай-ақ, <b>дайын өнімді сату</b> арқылы табыс табуға мүмкіндік бар.</p>`,
  },
  {
    kicker: 'Бірақ ұмытпаңыз',
    html: `<h2>Алдымен <span class="hl">келісім</span></h2>
      <p>Міндетті түрде өнім <b>авторымен қайта сатуға келісіп</b>, әр сатылымнан түсетін табысыңызды <b>алдын ала анықтап</b> алыңыз.</p>`,
  },
  {
    kicker: 'Менің айтқым келгені',
    html: `<p>Табыс табу үшін міндетті түрде <b>өз өніміңіз болуы шарт емес</b>.</p>
      <h2>Ең бастысы — аудиторияңыздың <span class="hl">сұранысын</span> түсіну</h2>
      <p>және соған сай шешім ұсыну.</p>`,
  },
  { type: 'cta' },
];

const total = slides.length;
const pad = (n) => String(n).padStart(2, '0');

const css = `
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Playfair:ital,opsz,wght@1,5..1200,400;1,5..1200,600&display=block');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter',sans-serif;font-variant-numeric:lining-nums;color:#FFF;background:#1A0606;position:relative}
.bg{position:absolute;inset:0;background:url('${photo}') center 35%/cover no-repeat}
.bg.soft{filter:blur(7px) saturate(1.1);transform:scale(1.06)}
.shade{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 30%,rgba(120,18,12,.72) 0%,rgba(60,8,6,.86) 55%,rgba(20,4,4,.95) 100%)}
.top{position:absolute;top:80px;left:90px;right:90px;display:flex;justify-content:space-between;align-items:center;font-family:'Oswald';font-weight:500;font-size:26px;letter-spacing:.14em;text-transform:uppercase;opacity:.75}
.content{position:absolute;left:90px;right:90px;top:190px;bottom:170px;display:flex;flex-direction:column;justify-content:center;gap:34px}
.kicker{font-family:'Playfair',serif;font-style:italic;font-weight:600;font-size:50px;line-height:1;color:#FF6A55}
h2{font-family:'Oswald',sans-serif;font-weight:700;font-size:92px;line-height:1.02;text-transform:uppercase;letter-spacing:.005em}
.hl{font-family:'Playfair',serif;font-style:italic;font-weight:400;color:#F6E3CF;text-transform:none;letter-spacing:0}
h2 .hl{font-size:.9em}
p .hl{font-size:1.1em;color:#FF8A76}
p{font-weight:400;font-size:40px;line-height:1.45;color:rgba(255,255,255,.88)}
p b,li b{font-weight:700;color:#fff}
ol{list-style:none;counter-reset:i;display:flex;flex-direction:column;gap:24px}
ol li{counter-increment:i;font-size:40px;line-height:1.3;padding-left:76px;position:relative}
ol li::before{content:counter(i);position:absolute;left:0;top:-10px;font-family:'Oswald';font-weight:700;font-size:62px;color:#FF6A55}
.chips{display:flex;flex-wrap:wrap;gap:16px 44px}
.chips span{font-family:'Oswald';font-weight:700;color:#FF6A55;font-size:54px}
.calc{display:flex;flex-direction:column;border-top:2px solid rgba(255,255,255,.25)}
.calc .row{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid rgba(255,255,255,.25);padding:28px 4px}
.calc span{font-family:'Playfair';font-style:italic;font-weight:400;font-size:44px;color:#F6E3CF}
.calc strong{font-family:'Oswald';font-weight:700;font-size:72px;color:#fff}
.bottom{position:absolute;bottom:80px;left:90px;right:90px;display:flex;justify-content:space-between;align-items:center;font-family:'Oswald';font-weight:500;font-size:26px;letter-spacing:.14em;text-transform:uppercase;opacity:.8}
.dots{display:flex;gap:10px}.dots i{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.35)}.dots i.on{background:#FF6A55;width:30px;border-radius:5px}
/* cover */
.cover .shade{background:linear-gradient(180deg,rgba(25,4,4,.9) 0%,rgba(60,8,6,.6) 28%,rgba(0,0,0,0) 50%,rgba(0,0,0,0) 85%,rgba(20,4,4,.5) 100%)}
.cover .content{top:70px;left:40px;right:40px;bottom:auto;justify-content:flex-start;align-items:center;text-align:center;gap:4px;text-shadow:0 4px 24px rgba(0,0,0,.45)}
.cover h1{font-family:'Oswald',sans-serif;font-weight:700;font-size:80px;line-height:1.0;text-transform:uppercase;letter-spacing:-.005em}
.cover .sub{font-family:'Playfair',serif;font-style:italic;font-weight:400;font-size:66px;line-height:1.15;color:#F6E3CF}
.cover .bottom{justify-content:center}
.cover .bg{background-position:center 18%}
.swipe{display:flex;align-items:center;gap:14px}
.arrow{width:50px;height:2px;background:#FFF;position:relative}.arrow::after{content:'';position:absolute;right:-1px;top:-6px;width:12px;height:12px;border-top:2px solid #FFF;border-right:2px solid #FFF;transform:rotate(45deg)}
/* cta */
.cta .content{align-items:center;text-align:center;gap:34px}
.word{font-family:'Oswald';font-weight:700;font-size:170px;color:#fff;line-height:1}
.cta p{font-size:40px}
`;

function dots(i) {
  return `<div class="dots">${slides.map((_, k) => `<i class="${k === i ? 'on' : ''}"></i>`).join('')}</div>`;
}

function page(s, i) {
  let body;
  if (s.type === 'cover') {
    body = `<div class="bg"></div><div class="shade"></div>
      <div class="content">
        <h1>Егер маған блог арқылы<br>срочно 100 000 теңге<br>керек болса,</h1>
        <div class="sub">мен не істер едім?</div>
      </div>
      <div class="bottom">${dots(i)}</div>`;
  } else if (s.type === 'cta') {
    body = `<div class="bg soft"></div><div class="shade"></div>
      <div class="top"><span>Сізге де керек пе?</span><span class="num">${pad(i + 1)} / ${pad(total)}</span></div>
      <div class="content">
        <p>Блог арқылы <b>шығынсыз табыс</b> табуды, <b>тегін оқырман</b> жинауды және <b>дайын өнімді сатуды</b> үйренгіңіз келсе:</p>
        <div class="kicker">Direct-ке жазыңыз</div>
        <div class="word">«РАЗБОР»</div>
      </div>
      <div class="bottom"><span>Жазылыңыз · Сақтап қойыңыз</span>${dots(i)}</div>`;
  } else {
    body = `<div class="bg soft"></div><div class="shade"></div>
      <div class="top"><span>100 000 ₸ жоспары</span><span class="num">${pad(i + 1)} / ${pad(total)}</span></div>
      <div class="content"><div class="kicker">${s.kicker}</div>${s.html}</div>
      <div class="bottom"><span class="swipe">Әрі қарай <span class="arrow"></span></span>${dots(i)}</div>`;
  }
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head>
    <body class="${s.type || ''}">${body}</body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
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
