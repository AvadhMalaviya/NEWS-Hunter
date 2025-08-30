from flask import Flask, render_template, request, redirect,flash
from bs4 import BeautifulSoup as soup
from urllib.request import urlopen

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for flashing messages

# In-memory storage for saved articles
saved_articles = {}

# Function to generate WhatsApp sharing link
def share_via_whatsapp(title, url):
    whatsapp_base_url = "https://wa.me/?text="
    message = f"Check out this news: {title} - {url}"
    return f"{whatsapp_base_url}{message}"

# Your existing fetch functions
def fetch_news_search_topic(topic):
    site = f'https://news.google.com/rss/search?q={topic}'
    op = urlopen(site)
    rd = op.read()
    op.close()
    sp_page = soup(rd, 'xml')
    news_list = sp_page.find_all('item')
    return news_list

def fetch_top_news():
    site = 'https://news.google.com/news/rss'
    op = urlopen(site)
    rd = op.read()
    op.close()
    sp_page = soup(rd, 'xml')
    news_list = sp_page.find_all('item')
    return news_list

def fetch_category_news(topic):
    site = f'https://news.google.com/news/rss/headlines/section/topic/{topic}'
    op = urlopen(site)
    rd = op.read()
    op.close()
    sp_page = soup(rd, 'xml')
    news_list = sp_page.find_all('item')
    return news_list

@app.route('/')
def index():
    return render_template('index.html', saved_articles=saved_articles)

@app.route('/trending')
def trending_news():
    news_list = fetch_top_news()
    return render_template('news.html', title="Trending🔥 News", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)

@app.route('/category', methods=['GET', 'POST'])
def category_news():
    if request.method == 'POST':
        topic = request.form['topic']
        if topic:
            news_list = fetch_category_news(topic)
            if news_list:
                return render_template('news.html', title=f"{topic} Category", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
            else:
                return render_template('error.html', message=f"No news found for {topic.capitalize()}.")
        else:
            return render_template('error.html', message="Please select a topic.")
    return render_template('category.html')

@app.route('/search', methods=['GET', 'POST'])
def search_news():
    if request.method == 'POST':
        topic = request.form['search_topic']
        if topic:
            news_list = fetch_news_search_topic(topic)
            if news_list:
                return render_template('news.html', title=f"Search Results for {topic}", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
            else:
                return render_template('error.html', message=f"No news found for {topic}.")
        else:
            return render_template('error.html', message="Please enter a topic to search.")
    return render_template('search.html')

@app.route('/save_article', methods=['POST'])
def save_article():
    url = request.form['url']
    title = request.form['title']
    title1 = request.form['title1']
    image = request.form['image']
    date = request.form['date']
    
    if url not in saved_articles:
        saved_articles[url] = {
            'title': title,
            'image': image,
            'date': date,
            'title1':title1
        }
        
        flash('Article saved successfully!', 'success')
    else:
        flash('Article is already saved!', 'info')
    
    if title1=="Trending🔥 News":
            return redirect(request.referrer)
    elif title1.split()[-1]=="Category":
            news_list = fetch_category_news(title1.split()[0])
            if news_list:
                return render_template('news.html', title=f"{title1.split()[0]} Category", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
            else:
                return render_template('error.html', message=f"he {title1.capitalize()}.")
    elif title1.split()[0]=="Search" :
            news_list = fetch_news_search_topic(title1.split()[3])
            if news_list:
                return render_template('news.html', title=f"Search Results for {title1.split()[3]}", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
            else:
                return render_template('error.html', message=f"No news found for {title1[3:0]}.")
    else:
        return redirect(request.referrer)

@app.route('/unsave_article/<path:url>')
def unsave_article(url):
    if url in saved_articles:
        title1 = saved_articles[url]['title1']  # Retrieve the category/source
        del saved_articles[url]
        flash('Article removed from saved!', 'success')
    else:
        flash('Article not found in saved!', 'error')
        return redirect(request.referrer)

    # Redirect logic similar to save_article
    if title1 == "Trending🔥 News":
        return redirect(request.referrer)
    elif title1.split()[-1] == "Category":
        news_list = fetch_category_news(title1.split()[0])
        if news_list:
            return render_template('news.html', title=f"{title1.split()[0]} Category", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
        else:
            return render_template('error.html', message=f"No news found for {title1.capitalize()}.")
    elif title1.split()[0] == "Search":
        news_list = fetch_news_search_topic(title1.split()[3])
        if news_list:
            return render_template('news.html', title=f"Search Results for {title1.split()[3]}", news_list=news_list, saved_articles=saved_articles, share_via_whatsapp=share_via_whatsapp)
        else:
            return render_template('error.html', message=f"No news found for {title1[3:0]}.")
    else:
        return redirect(request.referrer)

@app.route('/saved')
def saved_articles_page():
    return render_template('saved.html', saved_articles=saved_articles)

if __name__ == '__main__':
    app.run(debug=True)