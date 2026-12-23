#!/usr/bin/env python3
"""Builds index.html (ja) and en/index.html from tools/lp/{template.html,style.css} and the copy below.
Run: python3 tools/lp/build.py
LIVE_26: set to True once 2.6 is out on BOTH stores; it removes the "rolling out" labels."""
import hashlib, json, os, re
LIVE_26 = False
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
PH = json.load(open(os.path.join(H, 'phrases.json'), encoding='utf-8'))   # copied from the app (phrases.json)
KEYS = ['recommend', 'water', 'separate', 'bill', 'leftovers', 'card', 'toilet', 'delicious']
SPK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.500 9.500z"/><path d="M15.500 9a4 4 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/></svg>'
APPLE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.8-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M3 20.5V3.5c0-.59.34-1.11.84-1.35L13.69 12 3.84 21.85c-.5-.25-.84-.76-.84-1.35"/><path fill="#34A853" d="M16.81 15.12L6.05 21.34l8.49-8.49 2.27 2.27"/><path fill="#EA4335" d="M20.16 10.81c.35.2.59.58.59 1.19s-.24.98-.59 1.19l-2.29 1.32L15.39 12l2.48-2.48 2.29 1.29"/><path fill="#FBBC04" d="M6.05 2.66l10.76 6.22-2.27 2.27-8.49-8.49z"/></svg>'
def stores(at):
    return (f'<a class="store apple" href="https://apps.apple.com/app/id6760161339" data-store="AppStore" data-at="{at}" rel="noopener">{APPLE}<span><small>Download on the</small><b>App Store</b></span></a>'
            f'<a class="store play" href="https://play.google.com/store/apps/details?id=com.menufy.app" data-store="GooglePlay" data-at="{at}" rel="noopener">{PLAY}<span><small>Get it on</small><b>Google Play</b></span></a>')

LANGS = [('th','th-TH','🇹🇭','タイ語','Thai'),('ko','ko-KR','🇰🇷','韓国語','Korean'),('it','it-IT','🇮🇹','イタリア語','Italian'),('fr','fr-FR','🇫🇷','フランス語','French'),
 ('vi','vi-VN','🇻🇳','ベトナム語','Vietnamese'),('zh-Hans','zh-CN','🇨🇳','中国語（簡体）','Chinese (Simplified)'),('zh-Hant','zh-TW','🇹🇼','中国語（繁体）','Chinese (Traditional)'),
 ('es','es-ES','🇪🇸','スペイン語','Spanish'),('de','de-DE','🇩🇪','ドイツ語','German'),('en','en-US','🇺🇸','英語','English'),('ms','ms-MY','🇲🇾','マレー語','Malay'),
 ('id','id-ID','🇮🇩','インドネシア語','Indonesian'),('ar','ar-SA','🇦🇪','アラビア語','Arabic'),('ja','ja-JP','🇯🇵','日本語','Japanese')]

# original, (ja name, ja text, ja tags), (en name, en text, en tags), stamp: 0 surprise / 1 not what you'd think / 2 good pick
BLIND = [
 ('th','タイ','Thailand',[
  ('ต้มเลือดหมู',('豚の血のスープ','固めた豚の血と内臓が入った、澄んだスープ。タイでは朝ごはんの定番です。',['豚肉が入っています']),('Pork blood soup','A clear soup with cubes of set pork blood and offal. A classic Thai breakfast.',['Contains pork']),0),
  ('ข้าวมันไก่',('カオマンガイ','ゆで鶏をのせた、鶏のだしで炊いたごはん。辛くないので安心です。',[]),('Chicken rice','Poached chicken over rice cooked in chicken stock. Not spicy at all.',[]),2),
  ('ตำปูปลาร้า',('カニと発酵魚の青パパイヤサラダ','塩漬けの小ガニと発酵させた魚が入ります。辛くて、香りはかなり強め。',['エビ・カニが入っています','魚が入っています']),('Papaya salad with crab and fermented fish','Salted field crab and fermented fish. Hot, and very pungent.',['Contains shellfish','Contains fish']),1)]),
 ('ko','韓国','Korea',[
  ('선지해장국',('牛の血の酔いざましスープ','固めた牛の血と野菜を煮込んだスープ。お酒を飲んだ翌朝の定番です。',['牛肉が入っています']),('Ox blood hangover soup','Set ox blood and vegetables in a hearty broth. The classic morning-after soup.',['Contains beef']),0),
  ('닭발',('鶏の足先の激辛炒め','鶏のつま先を真っ赤な辛いたれで。コリコリした食感が人気です。',[]),('Fiery chicken feet','Chicken feet in a bright red chilli sauce, loved for their chewy bite.',[]),1),
  ('물냉면',('冷麺','冷たいスープの麺。麺はそば粉入りが多いので、そばアレルギーの人は要注意。',['そばが入っています']),('Cold buckwheat noodles','Noodles in an icy broth. They usually contain buckwheat, so take care with an allergy.',['Contains buckwheat']),2)]),
 ('it','イタリア','Italy',[
  ('Pizza ai peperoni',('パプリカのピザ','ペパロニのピザではありません。イタリア語の peperoni は「パプリカ」のこと。',['乳製品が入っています','小麦が入っています']),('Bell pepper pizza','Not a pepperoni pizza. In Italian, peperoni means bell peppers.',['Contains dairy','Contains wheat']),1),
  ('Trippa alla romana',('牛の胃のトマト煮込み','ハチノスをトマトで煮て、チーズをかけたローマの家庭料理。',['牛肉が入っています','乳製品が入っています']),('Roman-style tripe','Cow’s stomach stewed in tomato with pecorino. Roman home cooking.',['Contains beef','Contains dairy']),0),
  ('Pizza marinara',('トマトとにんにくのピザ','魚介もチーズものっていません。ナポリの、いちばん素朴なピザです。',['小麦が入っています']),('Tomato and garlic pizza','No seafood and no cheese: the simplest pizza in Naples.',['Contains wheat']),1)]),
 ('fr','フランス','France',[
  ('Steak tartare',('生の牛肉のタルタル','焼いたステーキは来ません。刻んだ生の牛肉に、卵黄や薬味を混ぜた料理です。',['生ものです','卵が入っています']),('Raw beef tartare','No grill involved: chopped raw beef mixed with egg yolk and seasonings.',['Served raw','Contains egg']),1),
  ('Croque-monsieur',('ハムとチーズのホットサンド','表面をこんがり焼いた、カフェの定番。迷ったらこれ。',['豚肉が入っています','乳製品が入っています']),('Toasted ham and cheese sandwich','Golden and crisp on top. A safe bet in any café.',['Contains pork','Contains dairy']),2),
  ('Andouillette grillée',('豚の腸のソーセージ','刻んだ豚の腸を詰めて焼いたもの。独特の強い香りで、好みが分かれます。',['豚肉が入っています']),('Pork intestine sausage','Chopped pork intestines, stuffed and grilled. The strong smell divides even the French.',['Contains pork']),0)]),
]
DISH = [
 ('padthai','ผัดไทยกุ้งสด',120,['shell','nut'],('海老のパッタイ','¥566','米麺を海老・卵・もやしと炒め、甘酸っぱいタマリンドソースで。'),('Pad thai with shrimp','$3.59','Rice noodles stir-fried with shrimp, egg and bean sprouts in tamarind sauce.')),
 ('friedrice','ข้าวผัดกุ้ง',130,['shell'],('海老チャーハン','¥613','ぷりっとした海老がのった、やさしい味の炒飯。'),('Shrimp fried rice','$3.89','Mild fried rice topped with plump shrimp.')),
 ('krapow','ผัดกะเพราหมูสับ ไข่ดาว',95,['pork'],('ガパオライス','¥448','豚ひき肉とホーリーバジルの炒めもの。目玉焼きのせ、辛め。'),('Basil pork with fried egg','$2.84','Minced pork stir-fried with holy basil. Spicy, with a fried egg.')),
 ('tomyum','ต้มยำกุ้ง',150,['shell'],('トムヤムクン','¥708','海老ときのこの、辛くて酸っぱいハーブスープ。'),('Tom yum goong','$4.49','Hot and sour herb soup with shrimp and mushrooms.')),
]
SHEET = ''.join(f'<div><img src="/lp/{d[0]}.webp" alt="" width="84" height="62"><p>{d[1]}<br>{d[2]} บาท</p></div>' for d in DISH)

C = {}
C['ja'] = dict(
 lang='ja', url='https://menufyjp.com/', ogp='ogp.png', oglocale='ja_JP', other='/en/', otherlang='en', othername='English', sc='/screens-v2', qr='qr.svg',
 title='Menufy — 撮るだけで、世界のメニューが読める。', desc='外国語のメニューを撮るだけで、料理名・説明・値段が日本語に。アレルギーの警告、店員に見せる注文票、会計チェックまで。14言語・サブスクなし・まず5回無料。',
 nav1='勘で注文', nav2='現地語フレーズ', nav3='料金', nav4='よくある質問', getapp='アプリを入手',
 h1='<span>撮るだけで、</span><br><span>世界のメニューが</span><br><span>読める。</span>', herolead='料理名も、説明も、値段も、あなたの言葉に。食べられないものは警告し、注文は画面を見せるだけです。',
 free='まず5回無料。会員登録もサブスクもありません。', qrtext='スマホのカメラで読み取ると、<br>お使いのストアが開きます。', qralt='アプリを入手するためのQRコード',
 demolabel='Menufyの体験デモ', tip='押してみて', shoot='シャッターを押す', reading='メニューを読んでいます…', listsub='タイ語 → 日本語　4品', listlabel='翻訳された料理', dietq='食べられないものは？', again='← もう一度撮る', ordermean='これをお願いします。', listen='読み上げる', hint0='タイのメニューが目の前にあります',
 blindh='<span>読めないまま頼むと、</span><span>何が来る？</span>', blindp='旅先のつもりで、勘でひとつ選んでください。本当にある料理です。', blindafter='気になる名前を押すと、料理が運ばれてきます。',
 talkh='<span>話せなくても、</span><span>伝わる。</span>', talkp='押すと、その国の言葉になります。アプリに入っているものと同じフレーズです。', langlabel='言語を選ぶ',
 billh='<span>この会計、</span><span>まちがい探し。</span>', billp='あなたが頼んだのは、海老のパッタイ・トムヤムクン・海老チャーハンを1つずつ。おかしな行が2つあります。押してみてください。', billv0='ヒント：トムヤムクンは、メニューでは150バーツでした。', billbtn='Menufyにまかせる', svc='サービス料 10%', vat='税 7%', total='合計',
 moreh='<span>食べる前から、</span><span>食べたあとまで。</span>', t1h='<span>メニューの写真を、</span><span>訳した料理に</span>', t1p='写真つきのメニューなら、どの料理の写真かをAIが見分けて添えます。名前を読んでもピンとこない料理が、ひと目でわかります。', sega='撮ったメニュー', segb='訳したあと',
 t2h='食べられないものに警告', t2p='アレルギーやハラルなどを一度選ぶだけ。AIの判定なので、重いアレルギーの方はお店にもご確認を。', t2a='食事制限を選ぶ画面', t3h='何を頼むか、迷わない', t3p='その店のおすすめと、1人・2人・4人のときの組み合わせを出します。', t3a='おすすめの料理の画面', t4h='注文は、見せるだけ', t4p='選んだ料理とアレルギーのお願いが、現地語の1枚に。', t4a='店員に見せる注文票の画面',
 t5h='値段は、いつもの通貨で', t5p='現地の価格の横に、日本円をならべて表示。一度取ったレートは圏外でも使えます。', t6h='おいしかった店を、忘れない', t6p='翻訳したメニューは無料のまま500件まで残り、店名や料理名で探せます。',
 priceh='<span>旅の日数だけ</span><span>決めてください。</span>', pricep='必要な回数を計算します。買い切りで有効期限はなく、余った分は次の旅で使えます。', days='旅の日数', meals='1日に読むメニュー', pricefine='1回で、メニュー1ページの翻訳か会計チェック1回。価格はお住まいの国のストアで変わります。',
 faqh='よくある質問', ctah='<span>次のメニューは、</span><span>読めます。</span>', ctap='旅の前に入れておけば、最初の一皿から使えます。まず5回無料。', fguide='メニューの読み方ガイド', ftripfy='旅程アプリ Tripfy', fpriv='プライバシーポリシー', fterms='利用規約', docknote='まず5回無料',
 b26='2.6から・順次配信中', per='回分', packs=[(25,'¥500'),(150,'¥1,100'),(400,'¥2,500')],
 t=dict(hint0='タイのメニューが目の前にあります',hint1='1品ずつ読んでいます',hint2='気になる料理の＋を押してください',hint3='この画面を店員さんに見せるだけ',add='%を選ぶ',bar='注文票を見せる（%品）',
  stamp=['おどろきの一皿','思ってたのと違う','いい勘です'],after1='もうひとつ、いってみますか？',after3='次は、頼む前にわかります。<a href="#get" data-smart="blind">アプリを入手する</a>',
  v1='1つ見つけました。あと1つあります。',vok='これは注文どおりです。',v2='130バーツ多く請求されています。アプリなら、店員に聞く文も現地語で出ます。',
  day1='%日',dayn='%日',meal1='%回',mealn='%回',ansb='%n回分なら、%p回パック（%y）',anss='無料の5回と合わせて、%r回余ります。',ans0='無料の5回と合わせて、ちょうど足ります。',free01='%n回なら、無料で足ります',free0='%n回なら、無料で足ります',free1='最初の5回は無料。買わずにそのまま使えます。'),
 diet=dict(shell=('エビ・カニ','エビ・カニが入っています'),pork=('豚肉','豚肉が入っています'),nut=('ナッツ','ナッツが入っています')),
 bill=[('海老のパッタイ','×1',120,1,'注文どおり'),('トムヤムクン','×1',180,0,'メニューより30バーツ高い'),('海老チャーハン','×1',130,1,'注文どおり'),('タイティー','×2',100,0,'注文していません')],
 faq=[('無料で使えますか？','はい。ダウンロードするだけで、最初の5回は無料です。会員登録もいりません。気に入ったら25回・150回・400回のパックから選べます。'),
  ('サブスクリプションですか？','いいえ、すべて買い切りです。買った回数に有効期限はなく、自動で更新されることもありません。'),
  ('Google翻訳との違いは？','Menufyはメニュー専用です。文字を置き換えるだけでなく、料理を1品ずつ理解して、説明・値段・警告をひとつにまとめます。おすすめ、現地語の注文票、会計チェックまで続けて使えます。'),
  ('手書きや黒板のメニューも読めますか？','はい。印刷、手書き、黒板、タブレットの画面に対応しています。文字がはっきり写るように撮ると、より正確に読めます。'),
  ('アレルギーがあっても使えますか？','食べられないものを登録すると、入っている可能性のある料理に警告が付き、注文票にもお願いの文が載ります。ただしAIによる判定なので、重いアレルギーをお持ちの方は必ずお店にもご確認ください。'),
  ('オフラインで使えますか？','翻訳にはインターネット接続が必要です。一度取得した為替レートは端末に残るので、履歴の換算は圏外でも見られます。'),
  ('撮った写真はどうなりますか？','翻訳のためだけに使い、サーバーには保存しません。翻訳の履歴はお使いの端末に保存されます。第三者への販売や共有はしません。'),
  ('機種変更しても、買った回数は残りますか？','はい。iPhoneはiCloud、AndroidはGoogleアカウントで引き継がれます。同じアカウントでログインしてください。'),
  ('会計チェックはどう使いますか？','食後にレシートを撮ると、注文した料理とメニューの価格に照らして1行ずつ確認します。頼んでいない品や高い請求を指摘し、店員に聞く文も用意します。1回分を使います。')],
)
C['en'] = dict(
 lang='en', url='https://menufyjp.com/en/', ogp='ogp-en.png', oglocale='en_US', other='/', otherlang='ja', othername='日本語', sc='/screens-v2/en', qr='qr-en.svg',
 title='Menufy — Read any menu. Just take a photo.', desc='Snap a foreign menu and read every dish, description and price in your language. Allergy alerts, an order card for staff and a bill check. 14 languages, no subscription, first 5 scans free.',
 nav1='Order blind', nav2='Phrases', nav3='Pricing', nav4='FAQ', getapp='Get the app',
 h1='<span>Read any menu.</span> <span>Just take</span> <span>a photo.</span>', herolead='Dish names, descriptions and prices in your language. Menufy flags what you can’t eat, and to order you just show your screen.',
 free='First 5 scans free. No sign-up, no subscription.', qrtext='Scan with your phone’s camera<br>to open your app store.', qralt='QR code to get the app',
 demolabel='Try Menufy', tip='Press it', shoot='Press the shutter', reading='Reading the menu…', listsub='Thai → English　4 dishes', listlabel='Translated dishes', dietq='Anything you can’t eat?', again='← Shoot again', ordermean='I’d like to order these, please.', listen='Say it aloud', hint0='You’ve just been handed a Thai menu',
 blindh='<span>Order blind.</span> <span>What will arrive?</span>', blindp='You’re abroad and can’t read a word. Trust your gut and pick one. Every dish is real.', blindafter='Tap a name and your dish comes out.',
 talkh='<span>Don’t speak it?</span> <span>Show it.</span>', talkp='Tap a phrase to turn it into the local language. These are the same phrases the app carries.', langlabel='Choose a language',
 billh='<span>Spot what’s wrong</span> <span>with this bill.</span>', billp='You ordered one pad thai, one tom yum goong and one shrimp fried rice. Two lines are off. Tap the ones you suspect.', billv0='Hint: tom yum goong was 150 baht on the menu.', billbtn='Let Menufy check', svc='Service charge 10%', vat='Tax 7%', total='Total',
 moreh='<span>From the first look</span> <span>to the last bite.</span>', t1h='The menu’s photos, matched to each dish', t1p='When a menu has photos, the AI works out which dish each one shows and places it there. You see what you’re getting, not just what it’s called.', sega='On the menu', segb='In Menufy',
 t2h='Know what to avoid first', t2p='Set allergies, halal and more once. Flags are AI-based, so confirm with the restaurant if an allergy is severe.', t2a='Choosing dietary needs', t3h='Never stuck choosing', t3p='See the restaurant’s highlights and a set for one, two or four people.', t3a='Recommended dishes', t4h='Order by showing', t4p='Your dishes and allergy notes on one card, in the local language.', t4a='Order card for staff',
 t5h='Prices you can feel', t5p='Your own currency sits beside every local price. The last exchange rate still works without signal.', t6h='Remember the good ones', t6p='Your last 500 menus stay on the phone for free. Search them by restaurant or dish.',
 priceh='<span>How long</span> <span>is your trip?</span>', pricep='We’ll work out the scans you need. Buy once, no expiry, and keep whatever’s left for the next trip.', days='Days away', meals='Menus a day', pricefine='One scan covers one menu page or one bill check. Prices vary by country in your app store.',
 faqh='Questions', ctah='<span>You’ll read</span> <span>the next one.</span>', ctap='Install it before you fly and it’s ready for your first meal. First 5 scans free.', fguide='Menu reading guides (Japanese)', ftripfy='Tripfy, our trip planner', fpriv='Privacy', fterms='Terms', docknote='First 5 scans free',
 b26='New in 2.6, rolling out', per='scans', packs=[(25,'$2.99'),(150,'$6.99'),(400,'$14.99')],
 t=dict(hint0='You’ve just been handed a Thai menu',hint1='Reading it dish by dish',hint2='Tap + on anything you fancy',hint3='Just show this to the staff',add='Choose %',bar='Show my order (%)',
  stamp=['Surprise','Not what you’d think','Good instinct'],after1='Feeling lucky? Try another.',after3='Next time, know before you order. <a href="#get" data-smart="blind">Get the app</a>',
  v1='Found one. There’s one more.',vok='That one matches your order.',v2='You’re being charged 130 baht too much. The app also gives you a question to show the staff, in their language.',
  day1='% day',dayn='% days',meal1='%',mealn='%',ansb='%n scans: get the %p pack (%y)',anss='With your 5 free scans, you’ll have %r left over.',ans0='With your 5 free scans, that’s exactly enough.',free01='1 scan? That’s free',free0='%n scans? That’s free',free1='Your first 5 scans cost nothing. No purchase needed.'),
 diet=dict(shell=('Shellfish','Contains shellfish'),pork=('Pork','Contains pork'),nut=('Nuts','Contains nuts')),
 bill=[('Pad thai with shrimp','×1',120,1,'Matches your order'),('Tom yum goong','×1',180,0,'30 baht above the menu price'),('Shrimp fried rice','×1',130,1,'Matches your order'),('Thai iced tea','×2',100,0,'You didn’t order this')],
 faq=[('Can I use it for free?','Yes. Your first 5 scans are free after you download, with no sign-up. After that, choose a pack of 25, 150 or 400 scans.'),
  ('Is it a subscription?','No. Every pack is a one-time purchase. Scans never expire and nothing renews.'),
  ('How is it different from Google Translate?','Menufy is made for menus. Instead of swapping words, it understands each dish and puts the description, price and warnings together. Then it helps you choose, order in the local language and check the bill.'),
  ('Can it read handwriting and chalkboards?','Yes: printed, handwritten, chalkboard and tablet menus. A sharp photo gives the most accurate result.'),
  ('Can I use it with food allergies?','Set what you can’t eat and Menufy flags dishes that may contain it and adds a note to your order card. The flags are AI-based, so if your allergy is severe, always confirm with the restaurant.'),
  ('Does it work offline?','Translation needs a connection. The last exchange rate stays on your phone, so conversions in your history still show without signal.'),
  ('What happens to my photos?','They’re used only to translate and are never stored on our servers. Your history stays on your device. We never sell or share your data.'),
  ('Do my scans survive a new phone?','Yes. They carry over through iCloud on iPhone and your Google account on Android. Sign in with the same account.'),
  ('How does the bill check work?','Photograph the receipt after your meal. Each line is checked against your order and the menu prices, and anything unordered or overpriced is flagged with a question for the staff. It uses one scan.')],
)
def build(code):
    c = dict(C[code]); j = 1 if code == 'ja' else 2
    thd = {'shell':'allergy-shellfish','pork':'no-pork','nut':'allergy-nut'}
    c['rows'] = ''.join(f'<div class="rw" style="--i:{i}"><img src="/lp/{d[0]}.webp" alt="" width="96" height="72" loading="lazy"><p class="bef" lang="th">{d[1]}<small>{d[2]} บาท</small></p><p class="aft">{d[3+j][0]}<small>{d[3+j][1]}</small></p></div>' for i, d in enumerate(DISH))
    c['sheet'] = SHEET; c['spk'] = SPK; c['css'] = re.sub(r'\n\s*', '\n', re.sub(r'/\*.*?\*/', '', rd(H, 'style.css'), flags=re.S)).strip()
    c['badge26'] = '' if LIVE_26 else f'<span class="badge">{c["b26"]}</span>'
    c['jsv'] = hashlib.md5(rd(ROOT, 'lp', 'lp.js').encode()).hexdigest()[:8]
    c['row5'] = ''.join(f'<button class="pal" tabindex="-1"><img src="/lp/{m}.webp" alt="" width="300" height="300" loading="lazy"></button>' for m in ('ramen','gyoza','sushi','omurice','pudding'))
    c['faqs'] = c['faq']; c['faq'] = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in c['faqs'])
    pk = c['packs']; c['packs'] = ''.join(f'<li><b>{n}</b><i>{c["per"]}</i><em>{p}</em></li>' for n, p in pk)
    data = dict(t=c['t'], keys=KEYS, mean={k: PH[code]['phrases'][k] for k in KEYS}, packs=[dict(n=n, p=p) for n, p in pk],
      dishes=[dict(id=d[0], th=d[1], p=d[2], has=d[3], n=d[3+j][0], c=d[3+j][1], d=d[3+j][2]) for d in DISH],
      diet={k: dict(n=v[0], tag=v[1], th=PH['th']['dietary'][thd[k]][0], m=PH[code]['dietary'][thd[k]][0]) for k, v in c['diet'].items()},
      blind=[dict(l=b[0], n=b[j], d=[dict(o=d[0], t=d[j][0], x=d[j][1], w=d[j][2], s=d[3]) for d in b[3]]) for b in BLIND],
      langs=[dict(c=l[0], v=l[1], f=l[2], n=l[2+j]) for l in LANGS if l[0] != code],
      phrases={l[0]: {k: PH[l[0]]['phrases'][k] for k in KEYS} for l in LANGS if l[0] != code},
      bill=[dict(n=b[0], q=b[1], p=b[2], ok=b[3], v=b[4]) for b in c['bill']])
    esc = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    c['data'] = esc(data)
    app = lambda os_, u: {"@type":"MobileApplication","name":"Menufy","operatingSystem":os_,"applicationCategory":"TravelApplication","description":c['desc'],"url":c['url'],"image":"https://menufyjp.com/"+c['ogp'],"downloadUrl":u,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}
    c['ld'] = esc({"@context":"https://schema.org","@graph":[
      {"@type":"Organization","name":"Menufy","url":"https://menufyjp.com","logo":"https://menufyjp.com/icon-512.png","sameAs":["https://www.instagram.com/menufy_translator/"]},
      app("iOS","https://apps.apple.com/app/id6760161339"), app("Android","https://play.google.com/store/apps/details?id=com.menufy.app"),
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q, a in c['faqs']]}]})
    html = re.sub(r'\{\{stores:(\w+)\}\}', lambda m: stores(m[1]), rd(H, 'template.html'))
    html = re.sub(r'\{\{(\w+)\}\}', lambda m: c[m[1]], html)
    assert '{{' not in html
    out = os.path.join(ROOT, 'index.html' if code == 'ja' else 'en/index.html')
    open(out, 'w', encoding='utf-8').write(html); print(out, len(html)//1024, 'KB')
for k in C: build(k)
