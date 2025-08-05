from collections import Counter
from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
import emoji


f = open('stop_hinglish.txt', 'r')
stop_words = f.read().split('\n')

def fetch_stats(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]
    num_messages = df.shape[0]
    words = []
    for message in df['message']:
        words.extend(message.split())

    extractor = URLExtract()
    urls = []
    for message in df['message']:
        urls.extend(extractor.find_urls(message))

    return num_messages, len(words), num_media_messages, len(urls)
    

def most_active_users(df):
    top_users = df['user'].value_counts()
    total_messages = df.shape[0]
    percentage = (top_users / total_messages) * 100
    percentage = percentage.round(2)
    return top_users, percentage


def create_wordcloud(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    new_df = df[df['user'] != 'group_notification']
    new_df = new_df[new_df['message'] != '<Media omitted>\n']

    def remove_stop_words(message):
        message = ' '.join([word for word in message.lower().split() if word not in stop_words])
        return message

    new_df['message'] = new_df['message'].apply(remove_stop_words)

    wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
    df_wc = wc.generate(' '.join(new_df['message']))
    return df_wc


def most_common_words(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    new_df = df[df['user'] != 'group_notification']
    new_df = new_df[new_df['message'] != '<Media omitted>\n']

    words = []
    for message in new_df['message']:
        for word in message.split():
            if word.lower() not in stop_words:
                words.append(word)

    return pd.DataFrame(Counter(words).most_common(20))


def emoji_helper(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    emoji_counter = Counter()
    for message in df['message']:
        emoji_counter.update([c for c in message if emoji.is_emoji(c)])

    return pd.DataFrame(emoji_counter.most_common(20), columns=['Emoji', 'Count'])


def monthly_timeline(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))
    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby(['only_date', 'year', 'month_num', 'month']).count()['message'].reset_index()

    

    return daily_timeline


def week_activity_map(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()