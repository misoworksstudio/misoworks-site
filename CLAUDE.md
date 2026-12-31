# MisoWorks 公式サイト(Claude Code 向け)

> **ユーザーとのやり取りは、常に日本語で行う。** 運用者はプログラマーではないので、説明はやさしい言葉で。

MisoWorks(個人のゲーム開発ブランド。Android と PC のブラウザ)の公式サイト。目的は、リリースしたアプリの紹介と Google Play への導線。
訪問者はスマホが中心。言語は日本語だけ。運用者の説明書は `README.md`。

## 場所と範囲(最優先)
- 書き込むのは、**このフォルダ(`_hub\misoworks-site\`)の中だけ**
- **ゲームのフォルダ(`E:\ゲーム開発\PureBlocks`・`Monochro`・`Wizdig` など)とは連携する。ただし読むだけで、書き込まない**(2026-12-02 ユーザー「がっつりゲームのフォルダとも連携してほしい」。最初の依頼の「読むことも含めて触らない」は、この指示で取り消し)
  - アプリの画像・説明・ポリシーは、ゲームのフォルダの原本から作る(推測で書かない)。場所は `_data/apps.yml` の `source`
  - 画像は `python _tools/sync_from_games.py` でコピーする。原本(ストアの説明文・ポリシー)が変わったら、この道具が知らせる → サイト版を直して `--mark-synced`
  - ゲームのことを書く・直すときは、まずそのゲームの `作業状況.md` と `CLAUDE.md` を読み、今の状態(公開したか・仕様が変わったか)に合わせる
  - **秘密は読まない**: 署名鍵(`*_signing` のフォルダ・`.keystore`・`.jks`)、`google-services.json`、パスワード、`export_credentials.cfg` など。広告 ID の本番の値もサイトに書かない
- ゲームのフォルダを直す必要があるとき(原本の誤りなど)は、自分で直さず、ユーザーに「そのゲームのフォルダで Claude Code に頼んでください」と伝える

## 技術構成
- **GitHub Pages + Jekyll**(GitHub Pages の標準の Jekyll。プラグインは使っていない)。ビルドは GitHub が自動で行う。Gemfile も GitHub Actions のワークフローもない
- リポジトリ名 `misoworks-site`、URL は `https://<アカウント名>.github.io/misoworks-site/`(独自ドメインなし)
- アカウント名に依存するのは `_config.yml` の `url` だけ(OGP と canonical の絶対 URL 用)。**サイト内のリンク・画像は必ず `relative_url` フィルターを通す**(`baseurl: /misoworks-site` が付く)。`/` で始まる生のパスを HTML に直書きしない
- JavaScript は使っていない(例外は運営者用の「書く画面」`write/index.html` だけ。ページの中に書いた小さなスクリプト。外部のライブラリは使わない)。Web フォントも使っていない(システムフォント)。CSS は `assets/css/style.css` の 1 枚だけ
- 「書く画面」(`/write/`): ブログの Markdown を組み立てて、GitHub の新規作成の画面(`/new/main/_posts?filename=…&value=…`)を開くだけ。ログインのしくみは足さない(GitHub のログインをそのまま使う)。`noindex`。メニューに出さない。記事の front matter の形(layout・title・category・summary)を変えたら、ここのスクリプトも直す
- Markdown は kramdown(GFM 入力)

## フォルダ構成
```
_config.yml            設定(url・トップの紹介文 hero・OGP 画像・記事の permalink)
_data/apps.yml         アプリのデータ(名前・説明・アイコン・スクショ・Play の URL・状態・ポリシーの URL)
_data/links.yml        SNS とメールアドレス
_data/categories.yml   ブログのカテゴリ(お知らせ / 開発日誌)と一覧ページの URL
_layouts/              default(外枠)/ page(文章のページ)/ post(記事)/ app(アプリ紹介)/ blog-list(記事一覧)
_includes/             head(title・description・OGP)/ header / footer / app-card(アプリの紹介)/ post-item(記事の一覧の 1 行)/ play-button / sns-links
_posts/                ブログ記事(YYYY-MM-DD-英字slug.md)
_templates/blog-post.md  記事のひな形(_ で始まるので公開されない)
_tools/preview.py      下見用の道具(下の「動作確認」)
_tools/sync_from_games.py  ゲームのフォルダから画像をコピーし、原本の変更を知らせる道具(sync_state.json に写した時の原本の印)
index.html             トップ(短い紹介文・アプリ・最新記事 3 件・SNS)
apps/index.html        アプリ一覧 / apps/<id>.md … アプリ紹介(front matter の app_id だけ。中身は apps.yml)
blog/index.html        記事一覧 / blog/news/・blog/devlog/ … カテゴリ別の一覧(filter_category)
links/index.html       リンク集
privacy/index.md       共通のプライバシーポリシー / privacy/<id>.md … アプリごと
404.html
sitemap.xml            検索エンジン用のページの一覧(site.pages と記事から自動。載せないページは front matter に sitemap: false。noindex・redirect・404 は自動で外す)。robots.txt は一番上の場所(misoworksstudio.github.io)にある
go/<sns の id>.html  SNS の中継のページ(/go/x/ など。ゲームの中の SNS ボタンが開く。行き先は links.yml。_layouts/redirect.html)
assets/css/style.css   見た目(色は :root の変数)
assets/apps/<id>/      アプリのアイコンとスクリーンショット
assets/images/         OGP・favicon・apple-touch-icon
assets/blog/           記事の画像
```

## 約束事
- **アプリの追加は「データ + 画像」だけ**: `_data/apps.yml` に 1 かたまり足す(`source` も)+ `sync_from_games.py` で画像 + `apps/<id>.md`(front matter だけ)+ `privacy/<id>.md`。レイアウトや一覧のページは直さない
- **リンク・連絡先の変更は `_data/links.yml` だけ**。メールアドレスや SNS の URL をページに直書きしない
- **ポリシーの本文は、ゲームの原本(`source.privacy_policy`)をそのまま写す。** 書き足したり言い換えたりしない(広告・データ収集・外部サービスについて推測で書かない)。共通のページ(`privacy/index.md`)はこのサイト自体のことだけ。サイトが Cookie・解析・フォーム・外部の読み込みを使い始めたら必ず直す。まだ書けない部分は `<p class="todo">TODO: …</p>`(点線の枠で目立つ)
- **アプリの並び順は、新しいゲームほど上**(2026-12-23 ユーザー決定)。`_data/apps.yml` に足すときは、いちばん上に足す
- **アプリのページに「特徴」の箇条書きは置かない**(2026-12-23 ユーザー決定「AI っぽい。大事なことは説明で押さえている」)
- **アプリの説明(`description`)には、ゲームそのものの面白さだけを書く。広告・課金の話は書かない**(2026-12-08 ユーザー決定「宣伝するうえで必要がない」)
- アプリの説明(`description`)は、ストアの説明文(`source.store_text`)と食い違わないようにする。ストアの文に古い・誤った表現がある(ゲームの `作業状況.md` に直す予定が書いてある)ときは、サイトは正しいほうに合わせる
- ゲームのフォルダには書き込まない(上の「場所と範囲」)
- 記事の URL の形(`permalink`)と、アプリの `id` は変えない(貼られたリンクが切れる)
- Instagram・note は 2026-12-23 からサイトの表示に出さない(`links.yml` の `hidden: true`。ユーザー「もう更新しない」)。中継のページ `/go/instagram/`・`/go/note/` は、全部のゲームの中のボタンが外れるまで残す
- **ゲームの中に入っている URL は、絶対に変えない・消さない**: `/privacy/<id>/`・`/apps/`・`/go/<sns の id>/`。アップデートしない人のアプリに何年も残る。SNS の行き先を変えるときは `links.yml` の url だけを直す(id は変えない)。SNS をやめても `go/` のページは消さない(サイトのトップへ移る)
- ポリシーのページは日本語(原本)の下に英語(`source.privacy_policy_en`)を並べる。ゲームが多言語なので英語は必須
- 公開の準備中のアプリは `listed: false`(トップとアプリ一覧に出さず、ポリシーのページだけ先に出す)
- 発信全体の方針(サイト・SNS・ゲームの中のリンクのつながり方)は、ハブの `共通の資料\発信の運用方針.md`
- **ブラウザで遊べるゲーム**(2026-12-29。Credit Breaker): `apps.yml` に `web_url` を書くと「PC のブラウザで遊ぶ」のボタンが出る。PC 版だけ公開中で Android 版がまだのときは `status: web_only`(印「PC ブラウザ版」・一言「Android 版は準備中です。」・押せない Google Play のボタンは出さない)
- アプリの段階は `status` で見せる(2026-12-03 ユーザー決定): `testing`(クローズドテスト中 →「クローズドテスト中」)/ `coming_soon`(製品版の審査中 →「配信準備中」)/ `released`(公開中 →「Google Play で入手」)。作っている途中は `listed: false`。表示の言葉は `_data/app_status.yml` だけで決める。公開前はボタンを押せない表示にする(Google Play のページが一般には開けないため)

## デザイン(決定済み)
- **シンプルな個人ブログの形**(2026-12-02 ユーザー「AI 感をなくしたシンプルなブログサイト風」)。全ページ幅 700px の 1 列。大きなヒーロー・見出しの色の棒・光る影・丸すぎる角・何でもカードで囲む、はやめた。飾りは細い線と余白だけ
- **ダーク / ライトの両方**。端末の設定(`prefers-color-scheme`)に自動で合わせる。切り替えボタンはなし(JavaScript を使わないため。ユーザー決定)。色は `style.css` の先頭の 2 つのかたまりだけで決める
  - ダーク: 背景 `#121417`(真っ黒 `#000` は使わない)・文字 `#F2F2F2`・補助 `#9CA3AC`・リンク `#7FE7C4`
  - ライト: 背景 `#FAFAF8`・文字 `#1D2024`・補助 `#5E656E`・リンク `#0B7A5C`(白地でミントは読みにくいので濃い緑)
- アクセントはミントグリーンの系統だけ。リンクと Google Play のボタンにだけ使う。ほかの色を足さない
- Google Play のボタン(`.btn-play`、ミント地 `#7FE7C4`)を各アプリでいちばん目立たせる。押せるところは高さ 44px 以上
- 記事はカードで囲まない(ユーザー決定)。読みやすさは行間 1.95・文字 17px・幅 700px で保つ。見出しは `word-break: auto-phrase` で言葉の切れ目で折り返す
- ロゴは文字だけの「**Miso**Works」(画像のロゴは作らない)
- 他者の素材・キャラクターは使わない
- 見た目を変えたら、ダークとライトの両方で確かめる(Playwright の `color_scheme`)

## 使っていない技術・やってはいけないこと
- Node.js 系(React / Next.js / Astro / Vite / npm のビルド)は使わない
- ログイン・コメント・いいね・問い合わせフォーム・アクセス解析・広告のタグは入れない(2026-12-02 ユーザーにも確認済み「付けないでいい」。編集は GitHub のログイン + 書く画面で足りる)
- 外部の CDN・Web フォント・JavaScript のライブラリを足さない(軽さを保つ)
- GitHub Pages が対応していない Jekyll プラグインを足さない(足すならユーザーと相談。基本は足さない)
- git の commit・push はユーザーに頼まれたときだけ

## ハブのやることリスト
- サイトを直したら、ハブの `やることリスト.md`(`E:\ゲーム開発\_hub\やることリスト.md`)も直す(終わったものに `[x]`・新しいやることを足す)。2026-12-03 ユーザー「やることリストは常に更新してほしい」

## GitHub に送る(git)
- このフォルダは git で `https://misoworksstudio@github.com/misoworksstudio/misoworks-site.git`(ブランチ `main`)とつないである(2026-12-02)。push すると GitHub Pages が自動で組み立てる
- **commit・push はユーザーに「上げて」と頼まれたときだけ。** 送る前に下の「動作確認」(build と check)を通す。送ったあと、GitHub Actions の結果と公開ページを確かめて報告する
  - 結果は `https://api.github.com/repos/misoworksstudio/misoworks-site/actions/runs?per_page=1`(公開のリポジトリなのでログインなしで読める)。失敗したら `check-runs/<job id>/annotations` にエラーの文が出る
- **送るアカウントは必ず misoworksstudio。** この PC の GitHub CLI(`gh`)は、MisoWorks とは別の個人のアカウントでログインしているので、**`gh` で push・リポジトリ操作をしない**。push は git だけで行う(リモートの URL に `misoworksstudio@` を入れてあるので、Git Credential Manager が MisoWorks の資格情報を使う)
- 作者の名前とメールは、このリポジトリだけの設定で `MisoWorks` / `363983917+misoworksstudio@users.noreply.github.com`(GitHub の非公開用アドレス)。個人の名前・メールを使わない
- ユーザーが GitHub の画面で直接直したと言ったら、先に `git pull` してから作業する

## 動作確認(直したら毎回)
この PC には Ruby / Jekyll がないので、Jekyll をまねた `_tools/preview.py`(Python)で組み立てて確かめる。
1. 一時フォルダ(スクラッチパッド)に Python の venv を作り、`python-liquid markdown pyyaml` を入れる(見た目の確認には `playwright` も。ブラウザは `channel="msedge"` で PC の Edge を使う)
2. `python _tools/preview.py build <出力先>` → `check <出力先>`(サイト内のリンク切れを調べる)→ `serve <出力先>`(http://localhost:8000/misoworks-site/)
3. Playwright で 375px 幅と 1280px 幅を撮り、横のはみ出しがないか・読みやすいかを見る(Edge の `--headless --window-size` は最小の幅があり 375px にならないので使わない)
- preview.py はこのサイトで使っている Liquid の書き方だけに対応している。**新しい書き方(フィルター・タグ)を使ったら、preview.py にも足すか、本物の GitHub Pages で確かめる**
- **`{% comment %}` の中に `{% … %}` や `{{ … }}` を書かない**(GitHub Pages の Jekyll は comment の中も読むので、`for` などがあると組み立てが失敗する。2026-12-02 に実際に失敗した。preview.py は見つけたら止まる)
- `{% include %}` は引数なしで使う(先に `assign` で変数を決める。preview.py が引数つきの include に対応していないため)
- 外へのリンク(Google Play など)は curl で開けるか確かめる
