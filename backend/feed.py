import feedparser

REGIONAL_FEEDS = {
    "en": [
        {"source_name": "Times of India", "url": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"},
        {"source_name": "The Hindu", "url": "https://www.thehindu.com/feeder/default.rss"},
        {"source_name": "Hindustan Times", "url": "https://www.hindustantimes.com/rss/topnews/rssfeed.xml"},
    ],
    "hi": [
        {"source_name": "Live Hindustan", "url": "https://livehindustan.com/rss"},
        {"source_name": "News18 Hindi", "url": "https://hindi.news18.com/rss/"}
    ],
    "mr": [
        {"source_name": "Maharashtra Times", "url": "https://maharashtratimes.com/rssfeedstopstories.cms"}
    ],
    "kn": [
        {"source_name": "OneIndia Kannada", "url": "https://kannada.oneindia.com/rss/feeds/oneindia-kannada-fb.xml"}
    ],
    "ml": [
        {"source_name": "Samayam Malayalam", "url": "https://malayalam.samayam.com/rssfeedstopstories.cms"}
    ],
    "te": [
        {"source_name": "Samayam Telugu", "url": "https://telugu.samayam.com/rssfeedstopstories.cms"}
    ]
}

for language, feed_list in REGIONAL_FEEDS.items():
    for feed in feed_list:
        feed_name = feed["source_name"]
        feed_url = feed["url"]
        parsed = feedparser.parse(feed_url)
        print(f"{language} - {feed_name}: {len(parsed.entries)} entries")
