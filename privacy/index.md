---
# サイト全体のプライバシーポリシー(共通のページ)
# ★本文はまだ書いていません。「TODO」の部分を、事実を確かめてから書き換えてください。
#   くわしくは README.md の「プライバシーポリシーの本文を埋める」
layout: page
title: プライバシーポリシー
permalink: /privacy/
description: MisoWorks のプライバシーポリシーです。
updated: 2026-12-02   # TODO: 本文を書いた日・直した日に変える
---

<p class="todo">TODO: はじめの説明文(だれが・何についての方針か)を書く。</p>

## アプリごとのプライバシーポリシー

アプリごとの内容は、それぞれのページをご覧ください。

{% for app in site.data.apps -%}
{%- if app.privacy_url -%}
- [{{ app.name }} のプライバシーポリシー]({{ app.privacy_url | relative_url }})
{% endif -%}
{%- endfor %}

## 収集する情報

<p class="todo">TODO: このサイト(とアプリ共通)で集める情報を書く。集めていないなら、そう書く。</p>

## 利用目的

<p class="todo">TODO: 集めた情報を何に使うかを書く。</p>

## 外部サービス

<p class="todo">TODO: 使っている外部のサービス(サイトの置き場所の GitHub Pages など)と、そのサービスのポリシーへのリンクを書く。</p>

## お問い合わせ先

このポリシーについてのお問い合わせは、次のメールアドレスまでお願いします。

<p><a href="mailto:{{ site.data.links.email }}">{{ site.data.links.email }}</a></p>

## 改定について

<p class="todo">TODO: 内容を変えるときの知らせ方を書く(例: このページで知らせる、など)。</p>
