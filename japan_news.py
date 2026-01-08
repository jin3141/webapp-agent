#!/usr/bin/env python3
"""
日本のニュース自動配信スクリプト
複数のRSSフィードから日本の最新ニュースを取得してSlackに投稿します
"""

import os
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from collections import defaultdict

# ニュースソースのRSSフィード
RSS_FEEDS = {
    "Yahoo!ニュース": "https://news.yahoo.co.jp/rss/topics/top-picks.xml",
    "NHKニュース": "https://www.nhk.or.jp/rss/news/cat0.xml",
    "共同通信": "https://www.kyodo.co.jp/feed/",
}

# 数字の絵文字
NUMBER_EMOJIS = [":one:", ":two:", ":three:", ":four:", ":five:",
                 ":six:", ":seven:", ":eight:", ":nine:", ":keycap_ten:"]


def fetch_rss(url: str, source_name: str) -> list[dict]:
    """RSSフィードからニュースを取得"""
    articles = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            content = response.read()

        root = ET.fromstring(content)

        # RSS 2.0形式
        for item in root.findall(".//item")[:5]:
            title = item.find("title")
            link = item.find("link")
            if title is not None and link is not None:
                articles.append({
                    "title": title.text.strip() if title.text else "",
                    "link": link.text.strip() if link.text else "",
                    "source": source_name
                })

        # Atom形式
        if not articles:
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            for entry in root.findall(".//atom:entry", ns)[:5]:
                title = entry.find("atom:title", ns)
                link = entry.find("atom:link", ns)
                if title is not None:
                    link_href = link.get("href") if link is not None else ""
                    articles.append({
                        "title": title.text.strip() if title.text else "",
                        "link": link_href,
                        "source": source_name
                    })
    except Exception as e:
        print(f"Error fetching {source_name}: {e}")

    return articles


def get_all_news() -> list[dict]:
    """全ソースからニュースを取得し、重複を除去"""
    all_articles = []
    seen_titles = set()

    for source_name, url in RSS_FEEDS.items():
        articles = fetch_rss(url, source_name)
        for article in articles:
            # タイトルの類似性で重複チェック（簡易版）
            title_key = article["title"][:30]
            if title_key not in seen_titles and article["title"]:
                seen_titles.add(title_key)
                all_articles.append(article)

    return all_articles[:10]  # TOP 10に制限


def format_slack_message(articles: list[dict]) -> dict:
    """Slack投稿用のメッセージを整形"""
    now = datetime.now()
    date_str = now.strftime("%Y年%m月%d日 %H:%M")

    lines = [
        f":jp: 【日本の話題のニュース TOP{len(articles)}】",
        f"{date_str} 時点",
        "=" * 40,
        ""
    ]

    for i, article in enumerate(articles):
        emoji = NUMBER_EMOJIS[i] if i < len(NUMBER_EMOJIS) else f"{i+1}."
        lines.append(f"{emoji} <{article['link']}|{article['title']}>")
        lines.append(f"   :link: {article['source']}")
        lines.append("")

    lines.append("=" * 40)

    return {
        "text": "\n".join(lines)
    }


def post_to_slack(message: dict) -> bool:
    """Slackにメッセージを投稿"""
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    if not webhook_url:
        print("Error: SLACK_WEBHOOK_URL environment variable not set")
        return False

    try:
        data = json.dumps(message).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status == 200
    except Exception as e:
        print(f"Error posting to Slack: {e}")
        return False


def main():
    print("Fetching news from RSS feeds...")
    articles = get_all_news()

    if not articles:
        print("No articles found")
        return

    print(f"Found {len(articles)} articles")

    message = format_slack_message(articles)

    # デバッグ用に出力
    print("\n--- Message Preview ---")
    print(message["text"])
    print("--- End Preview ---\n")

    if post_to_slack(message):
        print("Successfully posted to Slack!")
    else:
        print("Failed to post to Slack")


if __name__ == "__main__":
    main()
