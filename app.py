import feedparser
from flask import Flask, render_template_string
import datetime

app = Flask(__name__)

# 全世界のWeb広告ニュースソースのRSSフィードURLリスト
# ここにWeb広告関連のRSSフィードURLを追加してください
# 日本語、英語の主要なメディアをいくつか例示しています。
# ご自身でさらに探して追加・変更してください。
# RSSフィードは、ニュースサイトのフッターや「RSS」「Feed」アイコンから見つけられます。
RSS_FEEDS = {
    # 日本語メディア
    "MarkeZine (JP)": "https://markezine.jp/feed/index.xml",
    "TechCrunch Japan (JP)": "https://jp.techcrunch.com/feed/",
    "AdverTimes (JP)": "https://www.advertimes.com/feed/",
    "Web担当者Forum (JP)": "https://webtan.impress.co.jp/feed/rss.xml",

    # 英語メディア (グローバル)
    "Adweek (EN)": "https://www.adweek.com/feed/",
    "Marketing Dive (EN)": "https://www.marketingdive.com/feeds/news/",
    "The Drum (EN)": "https://www.thedrum.com/rss.xml",
    "ExchangeWire (EN)": "https://www.exchangewire.com/feed/",
    "Ad Age (EN)": "https://adage.com/rss",
    "MediaPost (EN)": "https://www.mediapost.com/rss/news/",
    "Search Engine Land (EN)": "https://searchengineland.com/feed",
    "Marketing Land (EN)": "https://marketingland.com/feed",
    "eMarketer (EN)": "https://www.emarketer.com/rss/",
    # "追加したいサイト名 (言語コード)": "そのサイトのRSSフィードURL",
}

@app.route('/')
def index():
    all_news = []
    for site_name, feed_url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                # タイトル、リンク、公開日、サイト名を取得
                title = entry.title
                link = entry.link
                
                # 公開日をdatetimeオブジェクトに変換（存在しない場合は現在時刻）
                published_date = datetime.datetime.now()
                if hasattr(entry, 'published_parsed'):
                    # feedparserのpublished_parsedはタプルなので、datetimeに変換
                    published_date = datetime.datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed'): # 更新日も考慮
                    published_date = datetime.datetime(*entry.updated_parsed[:6])
                
                all_news.append({
                    "title": title,
                    "link": link,
                    "site": site_name,
                    "published": published_date
                })
        except Exception as e:
            print(f"Error parsing feed from {site_name} ({feed_url}): {e}")
            # エラーが発生しても他のフィードの処理は続行

    # 最新のニュースが上に来るように日付でソート
    all_news.sort(key=lambda x: x['published'], reverse=True)

    # HTMLテンプレート（今回はPythonコード内に直接記述）
    # 後で別ファイルにすることも可能です
    html_template = """
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>全世界のWeb広告ニュース</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 20px;
                background-color: #f4f7f6;
                color: #333;
            }
            h1 {
                color: #0056b3;
                border-bottom: 2px solid #0056b3;
                padding-bottom: 10px;
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
            }
            h1 span {
                font-size: 0.7em;
                color: #666;
            }
            .news-list {
                list-style-type: none;
                padding: 0;
            }
            .news-item {
                background-color: #fff;
                border: 1px solid #ddd;
                margin-bottom: 10px;
                padding: 15px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }
            .news-item a {
                text-decoration: none;
                color: #007bff;
                font-weight: bold;
            }
            .news-item a:hover {
                text-decoration: underline;
            }
            .news-meta {
                font-size: 0.9em;
                color: #666;
                margin-top: 5px;
            }
        </style>
    </head>
    <body>
        <h1>全世界のWeb広告ニュース <span>({{ current_date }})</span></h1>
        <ul class="news-list">
            {% for news in news_items %}
            <li class="news-item">
                <a href="{{ news.link }}" target="_blank">{{ news.title }}</a>
                <div class="news-meta">
                    {{ news.site }} - {{ news.published.strftime('%Y年%m月%d日 %H:%M') }}
                </div>
            </li>
            {% endfor %}
        </ul>
    </body>
    </html>
    """
    # 今日の日付を取得して表示
    current_date_str = datetime.date.today().strftime('%Y年%m月%d日')
    return render_template_string(html_template, news_items=all_news, current_date=current_date_str)

if __name__ == '__main__':
    app.run(debug=True, port=8080)

