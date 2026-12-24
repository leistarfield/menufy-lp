#!/usr/bin/env python3
"""Builds tripfy/index.html (ja) and tripfy/en/index.html.   python3 tools/lp-tripfy/build.py
LIVE_20: 2.0 が App Store に出たら True にして作り直す（「2.0 で配信予定」の印が消える）。"""
import html, json, os, re
LIVE_20 = False
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
rd = lambda p: open(os.path.join(H, p), encoding='utf-8').read()
APP = 'https://apps.apple.com/app/id6779667530'
APPLE = re.search(r"APPLE = '(.*?)'\n", open(os.path.join(ROOT, 'tools/lp/build.py'), encoding='utf-8').read()).group(1)
C = {}
C['ja'] = dict(
 lang='ja', loc='ja_JP', url='https://menufyjp.com/tripfy/', other='/tripfy/en/', olang='en', oname='English', menufy='/', soon='2.0 で配信予定', next='次のバージョン 2.0 で加わること',
 title='Tripfy — 予約を渡すだけで、旅程になる。', desc='航空券、ホテル、レストラン。ばらばらに届く予約を、スクショ・PDF・メールのまま渡すだけで、日付順の旅程に。宿の取り忘れや乗り継ぎ時間も確認できる iPhone アプリ。',
 n1='抜けの確認', n2='旅のあいだ', n3='料金', n4='よくある質問', get='App Store で見る',
 h1='<span>予約を渡すだけで、</span><br><span>旅程になる。</span>', lead='航空券はメール、宿は予約アプリ、夕食は PDF。ばらばらの予約を Tripfy に渡すと、AI が読み取って日付順に並べます。',
 fine='iPhone 用・基本無料・会員登録なし',
 cards=[('メール','予約番号 SAMPLE','ご搭乗の案内 TF101','羽田 10:35 発<br>バンコク 15:05 着'),('スクリーンショット','予約確定','川沿いのホテル','1月15日 チェックイン<br>3 泊・2 名'),('PDF','ご予約票','夕食のご予約','1月16日 19:00<br>2 名さま・窓側'),('メール','予約番号 SAMPLE','お帰りの便 TF102','バンコク 13:50 発<br>羽田 22:05 着')],
 go='押して渡す', trip='バンコク', range='2027.1.15 (金) — 1.18 (月)', tlabel='できあがる旅程', st0='予約をひとつ押してみてください。',
 days=['1月15日 (金)','1月16日 (土)','1月17日 (日)','1月18日 (月)'],
 rows=[(0,'10:35','15:05','TF101 羽田 → バンコク','座席 24A'),(0,'17:00','','川沿いのホテル','3 泊'),(1,'19:00','','夕食','2 名・窓側'),(3,'13:50','22:05','TF102 バンコク → 羽田','座席 31C')],
 empty='渡した予約が、ここに並びます。', reading='読み取っています…', added='旅程に入りました', left='並びました。あと % 件です。', full='4 件が旅程になりました。押した順に関係なく、日付順です。',
 gh='<span>この旅程、</span><span>困る場所が 2 つあります。</span>', gp='台北と香港をまわる 4 日間。このまま出発すると困るところを、押して探してみてください。',
 board=[('1','4月9日',[('','羽田 → 台北','9:20 → 12:10')],('','台北のホテル','1 泊目')),('2','4月10日',[('','九份へ','10:00 から')],('','台北のホテル','2 泊目')),('3','4月11日',[('','台北 → 香港','15:00 → 17:00')],('n','香港の夜','予定なし')),('4','4月12日',[('','香港 → 台北','11:10 → 13:00'),('c','台北 → 羽田','13:45 → 17:40')],None)],
 g0='どこでしょう？', gbtn='答えを見る', gok='ここは大丈夫です。', gmore='もうひとつあります。', gdone='これで全部です。',
 gap={'n':('宿がありません','3 日目の夜に泊まる場所がありません。'),'c':('乗り継ぎ 45 分','着いてから次の便まで 45 分しかありません。')},
 gall='3 日目の宿がなく、4 日目の乗り継ぎは 45 分。Tripfy は旅程からこの 2 つを見つけて、出発前に知らせます。',
 dh='<span>出発前から、</span><span>帰りの空港まで。</span>',
 steps=[(1,'10-prep','出発前に、抜けを知らせる','宿のない夜、帰りの便、短い乗り継ぎ。旅程から見つけた抜けを 1 枚にまとめます。行き先の入国カードやビザは、確認日と公式サイトのリンクつきで案内します。'),(0,'00-home','旅のあいだは、次の予定だけ','開くと、次の予定と残り時間がいちばん上に。ターミナルも座席も予約番号も、探さずに出せます。時刻は現地の時計のままです。'),(0,'02-map','場所は、地図の上に','空港、宿、行きたいお店が地図に並びます。空港から市内への電車やタクシーも、時間と料金を比べて選べます。')],
 fh='<span>ほかにも、旅で使うことを。</span>',
 feats=[(0,'原本ごと、圏外でも','渡したメールや PDF はそのまま iPhone に残ります。機内でも QR コードを開けます。'),(0,'空いた時間を AI が提案','予約の合間に行ける場所を、まわる順番まで考えます。'),(0,'持ち物リスト','行き先と日数に合わせて作ります。' + ('前の旅のリストも使えます。' if LIVE_20 else '')),(1,'手でも、すぐ足せる','空港は 3 文字のコードを入れるだけ。時差も地図の位置も合わせます。'),(1,'家族にはリンクひとつ','アプリがない人も、ブラウザで日時と場所を見られます。予約番号は出しません。'),(1,'紙のしおりにもなる','旅程を A4 の PDF に。予約番号を入れるかどうかも選べます。'),(1,'使った金額の合計','予定に費用を書いておくと、通貨ごとに合計します。'),(0,'ロック画面で残り時間','フライトの出発までの時間を、ロック画面とホーム画面に出せます。')],
 ph='<span>旅程づくりは、ずっと無料。</span>', pp='毎月の AI 無料枠だけで足りる人も多いはずです。たくさん使う月だけ Pro にできます。', free='無料', free0='¥0', freel=['旅程・地図・原本の保存・iCloud 同期','AI 取り込み　毎月 5 回','AI プランと持ち物リスト　毎月 各 1 回'], pro0='¥480<small> / 月</small>', proy='年額は ¥2,900（7 日間の無料トライアルつき）', prol=['AI 取り込み・プラン・持ち物リストが使い放題','予約メールを転送するだけの自動取り込み','いつでも App Store の設定から解約'], pfine='税込の価格です。購読は自動で更新されます。',
 qh='よくある質問',
 faqs=[('どんな予約を読み取れますか？','航空券、ホテル、レストラン、列車、バス、レンタカー、体験などです。日本語でも英語でも、スクリーンショット・PDF・メールの文章のまま渡せます。読み取った内容は、保存する前に確認できます。'),('データはどこに置かれますか？','旅程と原本は、お使いの iPhone とご自身の iCloud に保存されます。AI で読み取るときだけ、その内容を Anthropic 社の Claude API に送ります。学習には使われません。共有リンクを作ったときは、その旅程を 60 日間サーバーに置きます。'),('圏外でも使えますか？','取り込んだ旅程と原本は圏外でも見られます。AI の読み取りと提案には通信が必要です。'),('家族と一緒に使えますか？','共有リンクを送ると、相手の Tripfy に同じ旅程が入ります。あとから変えた内容も、同じリンクで受け取れます。'),('Android 版はありますか？','準備中です。いまは iPhone（iOS 18.6 以降）で使えます。'),('対応している言語は？','日本語、英語、韓国語、繁体字中国語です。')],
 eh='<span>次の旅の予約を、</span><span>ひとつ渡してみてください。</span>', sb='旅先の食事は Menufy で', sp='メニューを撮るだけで、料理名も説明も日本語に。同じ開発者のアプリです。', privacy='プライバシーポリシー', terms='利用規約')
C['en'] = dict(
 lang='en', loc='en_US', url='https://menufyjp.com/tripfy/en/', other='/tripfy/', olang='ja', oname='日本語', menufy='/en/', soon='Coming in 2.0', next='Coming in version 2.0',
 title='Tripfy — Hand over your bookings. Get an itinerary.', desc='Give Tripfy your flight, hotel and dinner bookings as screenshots, PDFs or emails and it sorts them into one itinerary. It also spots nights without a hotel and tight connections. For iPhone.',
 n1='Find the gaps', n2='On the trip', n3='Pricing', n4='FAQ', get='View on the App Store',
 h1='<span>Hand over your bookings.</span> <span>Get an itinerary.</span>', lead='The flight is in an email, the hotel in an app, dinner in a PDF. Give them all to Tripfy and AI reads them into one trip, in date order.',
 fine='For iPhone. Free to start, no sign-up.',
 cards=[('Email','Ref. SAMPLE','Your flight, TF101','Tokyo 10:35<br>Bangkok 15:05'),('Screenshot','Confirmed','Riverside hotel','Check-in 15 January<br>3 nights, 2 guests'),('PDF','Reservation','Dinner reservation','16 January, 19:00<br>Table for 2, window'),('Email','Ref. SAMPLE','Return flight, TF102','Bangkok 13:50<br>Tokyo 22:05')],
 go='Tap to hand over', trip='Bangkok', range='Fri, Jan 15 — Mon, Jan 18, 2027', tlabel='The finished itinerary', st0='Tap any booking to try it.',
 days=['Fri, Jan 15','Sat, Jan 16','Sun, Jan 17','Mon, Jan 18'],
 rows=[(0,'10:35','15:05','TF101 Tokyo → Bangkok','Seat 24A'),(0,'17:00','','Riverside hotel','3 nights'),(1,'19:00','','Dinner','2 people, by the window'),(3,'13:50','22:05','TF102 Bangkok → Tokyo','Seat 31C')],
 empty='Your bookings will line up here.', reading='Reading…', added='In your trip', left='Sorted. % to go.', full='Four bookings, one trip, in date order whichever you tapped first.',
 gh='<span>This trip has</span> <span>two problems.</span>', gp='Four days in Taipei and Hong Kong. Tap what would catch you out if you left like this.',
 board=[('1','Apr 9',[('','Tokyo → Taipei','9:20 → 12:10')],('','Taipei hotel','Night 1')),('2','Apr 10',[('','Trip to Jiufen','From 10:00')],('','Taipei hotel','Night 2')),('3','Apr 11',[('','Taipei → Hong Kong','15:00 → 17:00')],('n','Night in Hong Kong','Nothing planned')),('4','Apr 12',[('','Hong Kong → Taipei','11:10 → 13:00'),('c','Taipei → Tokyo','13:45 → 17:40')],None)],
 g0='Where are they?', gbtn='Show me', gok='This one is fine.', gmore='There is one more.', gdone='That’s both of them.',
 gap={'n':('No place to stay','There is nowhere to sleep on night three.'),'c':('45 min to connect','Only 45 minutes between landing and the next flight.')},
 gall='No hotel on night three, and 45 minutes to connect on day four. Tripfy finds both in your itinerary and tells you before you go.',
 dh='<span>From before you leave</span> <span>to the flight home.</span>',
 steps=[(1,'10-prep','It tells you what’s missing','Nights without a hotel, no flight home, connections that are too short: everything it finds sits on one card. Arrival cards and visa rules come with the date they were checked and a link to the official site.'),(0,'00-home','On the trip, just what’s next','Open the app and the next plan is at the top with the time left. Terminal, seat and booking number are right there. Times stay in local time.'),(0,'02-map','Every place, on the map','Airports, your hotel and the places you want to go. You can also compare trains and taxis from the airport by time and fare.')],
 fh='<span>And the rest of the trip.</span>',
 feats=[(0,'Originals, even offline','Emails and PDFs you hand over stay on your iPhone, so the QR code opens in the air too.'),(0,'Ideas for free time','AI suggests places that fit between your bookings, in a sensible order.'),(0,'Packing lists','Made for your destination and number of days.' + (' You can reuse one from an earlier trip.' if LIVE_20 else '')),(1,'Quick to add by hand','Type a three-letter airport code and the time zone and map position are set.'),(1,'One link for family','People without the app can see times and places in a browser. Booking numbers stay hidden.'),(1,'On paper, too','Turn the trip into an A4 PDF, with or without booking numbers.'),(1,'What it all cost','Add a cost to any plan and see totals for each currency.'),(0,'Countdown on the Lock Screen','See the time to departure on your Lock Screen and Home Screen.')],
 ph='<span>Building itineraries is free.</span>', pp='The monthly AI allowance is enough for many people. Go Pro for the months you travel a lot.', free='Free', free0='$0', freel=['Itineraries, map, originals and iCloud sync','5 AI imports a month','1 AI day plan and 1 packing list a month'], pro0='$2.99<small> / month</small>', proy='or $17.99 a year with a 7-day free trial', prol=['Unlimited AI imports, plans and packing lists','Automatic import by forwarding booking emails','Cancel any time in your App Store settings'], pfine='US prices; they vary by country. Subscriptions renew automatically.',
 qh='Questions',
 faqs=[('What bookings can it read?','Flights, hotels, restaurants, trains, buses, rental cars, activities and more, in English or Japanese. Hand over a screenshot, a PDF or the text of an email. You check the result before it is saved.'),('Where is my data kept?','Your itinerary and originals stay on your iPhone and in your own iCloud. Only when AI reads a booking is its content sent to Anthropic’s Claude API, and it is not used for training. If you create a share link, that trip is kept on our server for 60 days.'),('Does it work offline?','Yes, for trips and originals you have already imported. AI reading and suggestions need a connection.'),('Can I use it with my family?','Send a share link and the same trip appears in their Tripfy. Later changes come through the same link.'),('Is there an Android version?','It is in the works. For now Tripfy runs on iPhone with iOS 18.6 or later.'),('Which languages does the app support?','English, Japanese, Korean and Traditional Chinese.')],
 eh='<span>Try it with</span> <span>one booking.</span>', sb='Eating out there? Menufy.', sp='Photograph a menu and read every dish in your language. By the same developer.', privacy='Privacy Policy', terms='Terms of Use')
def build(l):
    c = dict(C[l]); soon = '' if LIVE_20 else f'<span class="soon">{c["soon"]}</span>'
    card = lambda i, x: f'<button class="bk" data-i="{i}"><span class="ty"><span>{x[0]}</span><span>{x[1]}</span></span><b>{x[2]}</b><span class="raw num">{x[3]}</span><span class="go">{c["go"]}</span></button>'
    it = lambda x, n='': f'<button class="it{n}"' + (f' data-k="{x[0]}"' if x[0] else '') + f'>{x[1]}<span class="num">{x[2]}</span></button>'
    fl = lambda fs: '<div class="fl">' + ''.join(f'<div><h3>{h}</h3><p>{p}</p></div>' for _, h, p in fs) + '</div>'
    img = lambda n: f'/tripfy/img/{l}-{n}.webp'
    tpl = dict(c, css=re.sub(r'\n\s*', '', rd('style.css')), app=APP,
      store=f'<a class="store" href="{APP}" rel="noopener">{APPLE}<span><small>Download on the</small><b>App Store</b></span></a>',
      cards=''.join(card(i, x) for i, x in enumerate(c['cards'])),
      rows=''.join(f'<div class="rw"><div class="h num">{r[1]}<i>{r[2]}</i></div><div class="c">{r[3]}<span>{r[4]}</span></div></div>' for r in c['rows']),
      board=''.join(f'<div class="col"><h3 class="num"><small>DAY {d}</small>{t}</h3>{"".join(it(x) for x in p)}{it(n," nt") if n else ""}</div>' for d, t, p, n in c['board']),
      steps=''.join(f'<div class="step"><div>{soon if s else ""}<h3>{h}</h3><p>{p}</p></div><div class="pic"><img src="{img(n)}" alt="{h}" width="600" height="1304" loading="lazy"></div></div>' for s, n, h, p in c['steps']),
      feats=fl(c['feats']) if LIVE_20 else fl([f for f in c['feats'] if not f[0]]) + f'<h3 class="nx">{c["next"]}</h3>' + fl([f for f in c['feats'] if f[0]]),
      freel=''.join(f'<li>{x}</li>' for x in c['freel']), prol=''.join(f'<li>{x}</li>' for x in c['prol']),
      faqs=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in c['faqs']),
      data=json.dumps({k: c[k] for k in ('days','rows','empty','reading','added','left','full','gap','gok','gmore','gdone','gall')}, ensure_ascii=False),
      ld=json.dumps([{'@context':'https://schema.org','@type':'MobileApplication','name':'Tripfy','operatingSystem':'iOS 18.6','applicationCategory':'TravelApplication','description':c['desc'],'url':c['url'],'downloadUrl':APP,'image':'https://menufyjp.com/tripfy/ogp.png?v=2','offers':{'@type':'Offer','price':'0','priceCurrency':'JPY' if l=='ja' else 'USD'}},
        {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q, a in c['faqs']]}], ensure_ascii=False))
    s = re.sub(r'\{\{(\w+)\}\}', lambda m: tpl[m[1]], rd('template.html'))
    assert '{{' not in s
    out = os.path.join(ROOT, 'tripfy', '' if l == 'ja' else 'en', 'index.html'); open(out, 'w', encoding='utf-8').write(s); print(out, len(s))
for l in C: build(l)
