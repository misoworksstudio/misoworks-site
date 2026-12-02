---
# サイト全体(このウェブサイト)のプライバシーポリシー
# ★事実だけを書く。このサイトが Cookie・アクセス解析・フォーム・外部の読み込みを使い始めたら、ここも必ず直す。
#   GitHub Pages の IP アドレスの記録は、GitHub の公式の説明(About GitHub Pages の「Data collection」)で確かめた(2026-12-02)。
layout: page
title: プライバシーポリシー
permalink: /privacy/
description: MisoWorks のウェブサイトのプライバシーポリシーと、アプリごとのプライバシーポリシーの一覧です。
updated: 2026-12-02
---

MisoWorks(以下「運営者」)は、このウェブサイト(以下「本サイト」)における情報の取り扱いについて、以下のとおり定めます。アプリの中での情報の取り扱いは、アプリごとのプライバシーポリシーをご覧ください。

## アプリごとのプライバシーポリシー

{% for app in site.data.apps -%}
{%- if app.privacy_url -%}
- [{{ app.name }} のプライバシーポリシー]({{ app.privacy_url | relative_url }})
{% endif -%}
{%- endfor %}

## 1. 収集する情報

本サイトは、Cookie、アクセス解析ツール、広告、入力フォームを使用していません。運営者が本サイトを通じて、閲覧された方の情報を収集することはありません。

メールでお問い合わせをいただいた場合は、お名前(ご記入があれば)・メールアドレス・お問い合わせの内容を受け取ります。

## 2. 利用目的

メールでいただいた情報は、お問い合わせへの返信と、ゲームの不具合の修正・改善のためにだけ使います。法令に基づく場合を除き、ご本人の同意なく第三者に提供することはありません。

## 3. 外部サービス

本サイトは、GitHub, Inc. が提供する GitHub Pages で公開しています。GitHub Pages のサイトが閲覧されると、閲覧された方の IP アドレスが、安全のために GitHub によって記録・保存されます。GitHub による情報の取り扱いについては、以下をご覧ください。

- [GitHub のプライバシーに関する声明](https://docs.github.com/ja/site-policy/privacy-policies/github-general-privacy-statement)
- [GitHub Pages について(データの収集)](https://docs.github.com/ja/pages/getting-started-with-github-pages/about-github-pages#data-collection)

本サイトには、X・Instagram・note・Google Play など外部のサイトへのリンクがあります。リンク先での情報の取り扱いは、それぞれのサイトのプライバシーポリシーをご覧ください。

## 4. お問い合わせ

本ポリシーに関するお問い合わせは、以下までご連絡ください。

- 運営者: MisoWorks
- 連絡先: <a href="mailto:{{ site.data.links.email }}">{{ site.data.links.email }}</a>

## 5. プライバシーポリシーの変更

運営者は、必要に応じて本ポリシーを変更することがあります。変更した場合は、このページでお知らせします。

制定日: 2026 年 12 月 2 日
