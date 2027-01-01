import sys, re
sys.stdout.reconfigure(encoding='utf-8')
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def one(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)

one('<html lang=ko>', '<html lang=en>')
one('<title>피부 마이크로바이옴 데이터 점검 · 동의대학교</title>', '<title>Skin microbiome data check · Team 2</title>')
one('#case .lead:after{content:"  제품 효과와 런의 영향을 구분하기 어렵습니다."}',
    '#case .lead:after{content:"  The product effect and the run effect are hard to separate."}')
assert s.count("content:'시점과 런이 함께 달라져 제품 효과와 런의 영향을 구분할 수 없습니다.'") == 2
s = s.replace("content:'시점과 런이 함께 달라져 제품 효과와 런의 영향을 구분할 수 없습니다.'",
              "content:'Time point and run changed together, so the two effects cannot be separated.'")
one("#intro .ad:after{content:'피부 미생물이 달라졌는지 어떻게 확인할까요?'",
    "#intro .ad:after{content:'How would you check whether skin microbes really changed?'")
one('aria-label="이전"', 'aria-label="Previous"')
one('aria-label="다음"', 'aria-label="Next"')
one('aria-label="전체 화면"', 'aria-label="Full screen"')

CSS = r'''
/* 52 · English · v2 order */
body{letter-spacing:-.018em;word-break:normal}
h1,h2{letter-spacing:-.03em}
.business h2{font-size:46px}
#evidence small{color:#a9a9af}
#who .flow{grid-template-columns:284px 1fr 340px;margin-top:64px}
#who .routes span{font-size:26px}
#who .firms div{padding:22px 0}
.assign{display:block;font-size:22px;font-weight:560;color:#57575c;margin-top:8px}
#who .note{margin-top:30px;font-size:24px;color:#69696f}
.tag{position:absolute;top:26px;right:44px;font-size:19px!important;font-weight:650;border:2px solid #1d1d1f;border-radius:99px;padding:2px 16px;margin:0!important;color:#1d1d1f!important}
.lanes{width:1100px;margin:40px auto 0;display:grid;gap:40px}
.lane{display:grid;grid-template-columns:240px 1fr 240px;align-items:center}
.node{background:#f5f5f7;border-radius:18px;padding:17px 0;font-size:27px;font-weight:700}
.node.us{background:#39ff14}
.line{position:relative;margin:0 16px;border-top:3px solid #6e6e73}
.line.dash{border-top-style:dashed}
.line:after{content:"";position:absolute;right:-3px;top:-9px;width:13px;height:13px;border:solid #6e6e73;border-width:3px 3px 0 0;transform:rotate(45deg)}
.line span{position:absolute;left:0;right:0;bottom:12px;font-size:21px;color:#48484d;font-weight:580;line-height:1.25}
#headline .things{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;width:1100px;margin:38px auto 0;text-align:left}
#headline .things article{border:1.5px solid #c7c7cb;border-radius:18px;padding:15px 20px;height:176px;overflow:hidden}
#headline .things b{font-size:22px;display:block;margin-bottom:8px}
#headline .things p{font-size:19px;margin:0;color:#3a3a3e;line-height:1.42}
#headline .mini{border-collapse:collapse;width:100%}
#headline .mini th,#headline .mini td{font-size:16px;padding:4px 6px;text-align:left;border-bottom:1px solid #ddd;width:auto;font-weight:560}
#headline .mini th{font-weight:700;border-color:#26262a}
@media screen{#headline[data-n="0"] .things{visibility:hidden}#headline[data-n="1"] .things{animation:fade .45s both}}
#order .card{width:960px;margin:50px auto 0;border:2.5px solid #1d1d1f;border-radius:26px;padding:34px 48px;text-align:left}
#order .facts{font-size:28px;color:#1d1d1f;margin:0;line-height:1.5}
#order h3{font-size:29px;margin-top:30px}
#order ol{margin:14px 0 0;padding-left:1.3em;font-size:28px;line-height:1.6}
#order .tag2{margin-top:30px;font-size:23px;color:#69696f}
#report .page{display:grid;grid-template-columns:1.05fr 1fr;gap:10px 34px;width:1130px;margin:30px auto 0;text-align:left;border:1.5px solid #c7c7cb;border-radius:20px;padding:22px 30px;box-shadow:0 4px 24px #0001}
#report header{grid-column:1/-1;display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #1d1d1f;padding-bottom:10px;margin-bottom:6px}
#report header b{font-size:26px}
#report header span{font-size:16px;color:#69696f}
#report h3{font-size:22px;margin-bottom:6px}
#report ul{margin:0;padding-left:1.1em;font-size:20px;line-height:1.42}
#report li+li{margin-top:7px}
#report .runs{width:100%;border-collapse:collapse}
#report .runs th,#report .runs td{font-size:19px;padding:8px 8px;text-align:left;width:auto}
#report .runs th{font-weight:700}
#report .runs td{font-weight:560}
#report .need{font-size:19px;margin-top:14px;color:#1d1d1f;background:#f5f5f7;border-radius:12px;padding:11px 14px;line-height:1.4}
#different .three{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;width:1080px;margin:54px auto 0}
#different article{background:#f5f5f7;border-radius:22px;padding:30px 22px;height:226px}
#different article.ours{background:#e3ffda;border:2px solid #29be0d}
#different h3{font-size:29px}
#different article p{font-size:24px;margin-top:16px;color:#3a3a3e;line-height:1.45}
#different .fact{font-size:26px;color:#1d1d1f;margin-top:44px;font-weight:620}
#price .money{display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:24px;width:1100px;margin:54px auto 0}
#price article{border:1.5px solid #c7c7cb;border-radius:22px;padding:26px 18px;height:246px}
#price article.paid{background:#e3ffda;border:2px solid #29be0d}
#price article span{font-size:21px;color:#69696f;font-weight:600}
#price h3{font-size:30px;margin-top:12px}
#price article b{display:block;font-size:29px;margin-top:30px;line-height:1.35}
#price .why{font-size:27px;color:#1d1d1f;margin-top:40px}
#next .now{font-size:24px;color:#1d1d1f;background:#f5f5f7;border-radius:14px;padding:13px 18px;width:1100px;margin:30px auto 0}
#next .road{margin-top:56px}
#closing footer{line-height:1.6;font-size:21px}
.back{position:absolute;top:22px;left:0;width:100%;font-size:18px!important;color:#69696f!important;margin:0!important;letter-spacing:.02em}
.plain tr>*:nth-child(3){background:none!important;font-weight:inherit!important}
.plain thead th:nth-child(3){background:none!important;font-weight:700!important}
#recalc h2{font-size:42px}
#analogy .mapping h2{font-size:46px}
#report h2{font-size:40px}
.business small{padding:0 90px}
#different article.ours p{font-size:22px}
#next .now{font-size:22px}
#closing .roles{display:flex;justify-content:center;gap:36px;margin-bottom:6px}
#quotes p{font-size:24px}
#case .cite{font-size:19px;color:#a9a9af;margin-top:26px}
#different .ai{font-size:23px;color:#57575c;margin-top:16px}
#next .road{margin-top:46px}
#recalc .bars{width:980px;margin:40px auto 0;text-align:left}
#recalc .grp{margin-top:26px}
#recalc .grp>b{font-size:26px}
#recalc .bar{display:flex;align-items:center;gap:14px;margin-top:10px;font-size:22px;font-weight:620}
#recalc .bar i{display:block;height:30px;border-radius:6px;background:#1d1d1f}
#recalc .bar.w4 i{background:#39ff14;border:1px solid #29be0d}
#recalc .bar span{width:120px;color:#57575c;font-weight:560}
#recalc small{line-height:1.5}
'''
one('\n</style><main>', CSS + '\n</style><main>')

dots = lambda n, cls: f'<div class="dots {cls}">' + '<i></i>' * n + '</div>'
pairs = lambda n: '<div class="dots both">' + '<span class=pair><i></i><i></i></span>' * n + '</div>'

MAIN = f'''<main>
<section id=cover><img data-a="face" alt="Close-up of skin"><article>For teams running skincare trials<h1>Skin microbiome<br><mark>data check</mark></h1></article><footer><b>Team 2</b>　Soomi Jang　Seungmin Lee　Sejun Park</footer><span class="number">01</span></section>
<section id=intro><img data-a="product" alt="Benzac Microbiome Equaliser package"><h1 class=ad><span>A moisturiser sold in Singapore</span>Benzac<br><mark>Microbiome</mark> Equaliser</h1><h1 class=ask>How would you check<br>whether skin microbes<br><mark>really changed?</mark></h1><small>Retailer listing: watsons.com.sg · not the product in the study that follows</small><span class="number">02</span></section>
<section id=bio><h2>How do the <mark>microbes</mark> on our skin change?</h2><p class=lead>Teams compare which microbes are present, and in what proportions, before and after use.</p>
<div class=grid><figure><div class=crop><img data-a="face" alt="Skin surface on the cheek"></div><figcaption>Skin<span>Samples taken before and after use</span></figcaption></figure>
<div class="arrow second">→</div><figure class=second><img data-a="micro" alt="Illustration of microbes on the skin surface"><figcaption>Skin microbiome<span>The microbes living on skin</span></figcaption></figure>
<div class="arrow third">→</div><figure class=third><img class=lab data-a="seq" alt="Sequencing machine"><figcaption>Sequencing<span>Reading the microbes’ DNA</span></figcaption></figure></div><span class="number">03</span></section>
<section id=analogy><div class=press><h2>Print the same photo twice on the same printer?</h2>
<img class=printer data-a="printer" alt="Printer"><figure class=source><img data-a="face" alt="Original photo"><figcaption>Original</figcaption></figure>
<figure class=sheet><img data-a="face" alt="First print"><figcaption>First print</figcaption></figure>
<figure class="sheet faint"><img data-a="face" alt="Second print, slightly paler"><figcaption>Second print</figcaption></figure>
<p>Colours can shift with the state of the ink and nozzles.</p></div>
<div class=mapping><h2>Same machine, different runs — <mark>results can differ</mark></h2><p>A sequencing machine reads many samples’ DNA in one go — one ‘run’.</p>
<img data-a="seq" alt="Sequencing machine"><table><tr><th>Printer</th><th>Sequencing machine</th></tr><tr><td>One print</td><td>One sequencing run</td></tr><tr><td>Ink and nozzles</td><td>Reagents and machine state</td></tr><tr><td>Colour difference</td><td>Difference in measurements</td></tr></table></div><span class="number">04</span></section>
<section id=case><h2>We analysed data from 25 people in a study of a different product</h2><p class=lead>In the paper, the average share of one skin bacterium, <i>Cutibacterium</i>, rose from 10.01% to 26.41%.</p>
<div class=grid><figure><img data-a="samples" alt="25 samples"><figcaption>25 samples before use</figcaption><b class=run><mark>Run 242</mark></b></figure>
<img class=device data-a="seq" alt="Sequencing machine"><figure><img data-a="samples" alt="25 samples"><figcaption>25 samples after 4 weeks</figcaption><b class=run><mark>Run 243</mark></b></figure></div>
<small>Average relative abundance: Hwang et al. (2021) · Run assignment: our reanalysis of ENA PRJEB44885 · Week 0 vs week 4</small>
<div class=black><div class=q><h2>Did this change come from<br>the <em>cosmetic</em>,<br>or from the <em>run</em>?</h2></div>
<div class=conclusion><h2>In this study, the two<br><em>could not be separated.</em></h2><p>Testing again to prove the effect would cost more time and money.</p><p class=cite>Correction methods “cannot work if batch completely confounds the key variable” — Ling et al. 2022 (ConQuR)</p></div>
</div><span class="number">05</span></section>
<section id=evidence class=business><h2>We checked 48 public skin-microbiome studies ourselves</h2><div class=total>23 <span>/ 48</span></div><p>Run assignment could not be confirmed from the public data</p><small>The institutions may hold internal records · Our review of public files, December 2026</small><span class="number">06</span></section>
<section id=who class=business><h2>Who decides the <mark>run assignment?</mark></h2>
<div class=flow><figure><img data-a="lab" alt="Researcher reviewing a test plan"><figcaption>Research team</figcaption></figure><div class=routes><span>samples · order form</span></div><div class=firms><div>Sequencing provider<br>or facility<b class=assign>assigns samples to runs</b></div></div></div>
<p class=note>We don’t know how the earlier trial’s runs were assigned.</p><span class="number">07</span></section>
<section id=headline class=business><p class=tag>Plan</p><h2>So results can speak for the product,<br>we start with <mark>the order form</mark></h2>
<div class=lanes>
<div class=lane><div class=node>Research team</div><div class="line"><span>samples · order form · sequencing fee</span></div><div class=node>Sequencing provider</div></div>
<div class=lane><div class="node us">Us</div><div class="line dash"><span>order-form wording · run-record template · report after results</span></div><div class=node>Research team</div></div>
</div>
<div class=things><article><b>Order-form wording</b><p>“Sequence each participant’s before and after samples in the same run. Provide a run record for every sample.”</p></article><article><b>Run-record template</b><table class=mini><tr><th>Sample</th><th>Run</th><th>Flow cell</th><th>Date</th></tr><tr><td>S01, week 0</td><td>…</td><td>…</td><td>…</td></tr><tr><td>S01, week 4</td><td>…</td><td>…</td><td>…</td></tr></table></article><article><b>Report after results</b><p>Which run each sample was read in, and how far the results can be trusted. Paid from study two (plan).</p></article></div>
<span class="number">08</span></section>
<section id=order class=business><h2>A <mark>hypothetical</mark> order</h2>
<div class=card><p class=facts><b>25 people</b> · <b>50 samples</b>, before and after use · results due <b>3 weeks after the last sample arrives</b></p>
<h3>Two lines the team adds to the order form</h3><ol><li>Each person’s before and after samples go in the <b>same run</b>.</li><li>A <b>run record</b> for every sample (run number · flow cell · date).</li></ol></div>
<p class=tag2>Hypothetical · providers’ answers and any extra cost: not yet confirmed</p><span class="number">09</span></section>
<section id=compare class=business><h2>Before the study, <mark>review the run assignment</mark></h2><div class=examples><article class=actual><h3>The published study</h3><div class=band><b>Run 242<span>25 before use</span></b>{dots(25,'before')}</div><div class=band><b>Run 243<span>25 after use</span></b>{dots(25,'after')}</div></article><div class=arr>→</div><article class=proposed><h3>Example of our proposal</h3><div class=band><b>Run 1<span>13 people, before &amp; after</span></b>{pairs(13)}</div><div class=band><b>Run 2<span>12 people, before &amp; after</span></b>{pairs(12)}</div></article></div><small>Black = before use · Green = after use · Each stacked pair is one person · Proposal is an example<br>Methods papers: spread groups across batches, or store samples and process them together (Leek 2010 · Kim 2017)</small><span class="number">10</span></section>
<section id=report class=business><h2>After the results, <mark>a check</mark> — a sample from a public trial</h2>
<div class=page><header><b>Run assignment &amp; quality review</b><span>Sample report · public data, ENA PRJEB44885</span></header>
<div><h3>Findings</h3><ul><li>All 25 participants’ before-use and week-4 samples were read in different runs.</li><li>No run was shared by the two time points, so the run effect cannot be separated from the before–after difference.</li><li>Proportions per time point can be reported, but there is not enough basis to read the difference as a product effect.</li></ul></div>
<div><table class=runs><tr><th>Time point</th><th>Samples</th><th>Run (samples)</th></tr><tr><td>Week 0</td><td>25</td><td>242 (25)</td></tr><tr><td>Week 2</td><td>25</td><td>241 (22), 244 (3)</td></tr><tr><td>Week 4</td><td>25</td><td>243 (25)</td></tr></table>
<p class=need><b>Needs checking:</b> the planned assignment table is not in the public data, so plan and actual runs could not be compared.</p></div></div>
<small>English summary of our 3-page sample report (written in Korean) · one public trial</small><span class="number">11</span></section>
<section id=different class=business><h2>Good services already exist — <mark>here’s what we add</mark></h2>
<div class=three><article><h3>Sequencing providers &amp; facilities</h3><p>Study-design advice on request</p></article><article><h3>Sequencing marketplaces</h3><p>Help you find a provider<br>One point of contact</p></article><article class=ours><h3>Us</h3><p>Before &amp; after in the same run<br>+ analysis report after results</p></article></div>
<p class=fact>Of 16 service pages we read, <b>none</b> said they spread samples evenly across runs by default.</p><p class=ai>AI can run these checks too — but without a run record, it can’t tell either.</p><small>Public web pages, December 2026 · 7 of 16 offer design advice on request<br>Pages show only what providers publish · we found no Singapore facility page</small><span class="number">12</span></section>
<section id=price class=business><h2>One study — <mark>how we would charge</mark></h2>
<div class=money><article><span>Before ordering</span><h3>Order-form lines</h3><b>Free</b></article><article class=paid><span>After the results</span><h3>Analysis report</h3><b>First study free,<br>then per study (plan)</b></article><article><span>Sequencing</span><h3>Sequencing fee</h3><b>Paid directly<br>to the provider</b></article></div>
<p class=why>Why pay: the report does the analysis and states how far the results can be trusted.</p><small>No one has paid yet · in the first study, we’ll ask what price would make sense</small><span class="number">13</span></section>
<section id=next class=business><h2>Where we are, <mark>and what’s next</mark></h2>
<p class=now><b>Now</b> — revenue 0 · partner providers &amp; research teams 0 · 48 public studies checked · 1 sample report</p>
<div class=road><article><b>01</b><h3>Ask providers</h3><p><strong>2+ sequencing providers</strong><br>Do they accept the condition?<br>At what price?</p></article><article><b>02</b><h3>First study, free</h3><p><strong>1 research team</strong><br>Measure usefulness, price<br>and our time per study</p></article><article><b>03</b><h3>Paid from study two</h3><p><strong>If the yardstick is met</strong><br>Do they come back?</p></article></div>
<small>Plan · dates not yet set · Yardstick, agreed before the study: the report changed a decision ·<br>the team names a price for its next study · our cost per study is below that price</small><span class="number">14</span></section>
<section id=closing><h2>Did the skin microbes really change<br>because of the <em>cosmetic</em>?</h2>
<p>We’d like to run a research team’s first study with them, free.<br>Please introduce us to teams in Singapore planning a skin-effect trial.</p>
<footer><div class=roles><span>Soomi Jang · Presenter, evidence &amp; business plan</span><span>Seungmin Lee · Business-plan review</span><span>Sejun Park · Design &amp; Q&amp;A prep</span></div></footer><span class="number">15</span></section>
<section id=quotes class=business><p class=back>Back-up slide · for questions</p><h2>Is the <mark>cheapest provider</mark> always the best?</h2>
<p>Hypothetical · 25 people, 50 samples · due 3 weeks after the last sample arrives</p>
<table class="quotes plain"><thead><tr><th>Item</th><th>Provider A</th><th>Provider B</th><th>Provider C</th></tr></thead>
<tbody><tr><th>Cost</th><td>Lowest</td><td>Not confirmed</td><td>Not confirmed</td></tr>
<tr><th>Turnaround</th><td>2 weeks</td><td>3 weeks</td><td>4 weeks</td></tr>
<tr><th>Same run, before &amp; after</th><td>No</td><td>Yes</td><td>Yes</td></tr>
<tr><th>Run record per sample</th><td>Provided</td><td>Provided</td><td>Provided</td></tr></tbody></table>
<small>Hypothetical providers, not real quotes · no provider is recommended</small><span class="number">A</span></section>
<section id=recalc class=business><p class=back>Back-up slide · for questions</p><h2>Without six genera found mostly in the before-use run,<br>the <mark><i>Cutibacterium</i> change nearly disappears</mark></h2>
<div class=bars><div class=grp><b>All genera</b><div class=bar><span>Week 0</span><i style="width:271px"></i>10.35%</div><div class="bar w4"><span>Week 4</span><i style="width:657px"></i>25.10%</div></div>
<div class=grp><b>Without the six genera</b><div class=bar><span>Week 0</span><i style="width:636px"></i>24.30%</div><div class="bar w4"><span>Week 4</span><i style="width:663px"></i>25.33%</div></div></div>
<small>Our recalculation from the public data · the ‘without’ values are not in the sample report · criterion chosen after seeing the results<br>We do not claim these genera are contamination · Paper’s values: 10.01% → 26.41% (Hwang et al. 2021) — why they differ from ours is not known</small><span class="number">B</span></section></main>'''

i0, i1 = s.index('<main>'), s.index('</main>') + len('</main>')
s = s[:i0] + MAIN + s[i1:]

one('steps=[[0,0],[1,0],[1,1],[2,0],[2,1],[2,2],[3,0],[3,1],[3,2],[4,0],[4,1],[4,2],[4,3],[5,0],[6,0],[7,0],[7,1],[8,0],[8,1],[9,0],[10,0],[11,0],[12,0],[13,0],[13,1]]',
    'steps=[[0,0],[1,0],[1,1],[2,0],[2,1],[2,2],[3,0],[3,1],[3,2],[4,0],[4,1],[4,2],[4,3],[5,0],[6,0],[7,0],[7,1],[8,0],[9,0],[9,1],[10,0],[11,0],[12,0],[13,0],[14,0],[14,1],[15,0],[16,0]]')
one("((p===4&&k>=2)||p===11||p===13)?'black':'white'", "((p===4&&k>=2)||p===5||p===14)?'black':'white'")
one('onresize();go(0);', "onresize();{const h=location.hash.match(/s=(\\d+)/);go(h?+h[1]:0)}")
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
