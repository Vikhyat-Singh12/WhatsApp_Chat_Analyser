import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import preprocessor, helper
import sys
import warnings
warnings.filterwarnings("ignore")

st.sidebar.title("WhatsApp Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Choose a file")
if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess_whatsapp_data(data)

    user_list = df['user'].unique().tolist()
    user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    st.sidebar.subheader("Select User")
    selected_user = st.sidebar.selectbox("Show analysis wrt", user_list)

    if st.sidebar.button("Show Analysis"):
        st.header("Top Statistics")
        st.title("WhatsApp Chat Analysis of {}".format(selected_user))

        num_message, length, num_media, urls = helper.fetch_stats(selected_user, df)
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.header("Total Messages")
            st.title(num_message)

        with col2:
            st.header("Total Words")
            st.title(length)

        with col3:
            st.header("Media Shared")
            st.title(num_media)

        with col4:
            st.header("Total URLs")
            st.title(urls)


        # timeline
        col1, col2 = st.columns(2)

        with col1:
            st.title("Monthly Timeline")
            timeline = helper.monthly_timeline(selected_user, df)
            fig,ax = plt.subplots()
            plt.plot(timeline['time'], timeline['message'], color='green')
            plt.xticks(rotation=45)
            st.pyplot(fig)

        with col2:
            st.title("Daily Timeline")
            daily_timeline = helper.daily_timeline(selected_user, df)
            fig,ax = plt.subplots()
            plt.plot(daily_timeline['only_date'], daily_timeline['message'], color='blue')
            plt.xticks(rotation=45)
            st.pyplot(fig)
    

        # activity map
        st.title("Activity Map")
        col1, col2 = st.columns(2)

        with col1:
            st.header("Most Busy Day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig,ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values,color='orange')
            plt.xticks(rotation=45)
            st.pyplot(fig)

        with col2:
            st.header("Most Busy Month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig,ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='green')
            plt.xticks(rotation=45)
            st.pyplot(fig)

        if selected_user == "Overall":
            st.title("Most Active Users")
            col1, col2 = st.columns(2)

            # Get full user message counts and percentages
            all_users, percentage = helper.most_active_users(df)

            # For plotting: take only top 5 users
            top_users = all_users.head(5)
            top_names = top_users.index
            top_counts = top_users.values

            with col1:
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.bar(top_names, top_counts, color='skyblue')
                plt.xticks(rotation=45, ha='right')
                st.pyplot(fig)

            # For table: use all users
            with col2:
                st.dataframe(pd.DataFrame({
                    'User': all_users.index,
                    'Messages': all_users.values,
                    'Percentage': percentage.values
                }))

        st.title("Wordcloud")
        wordcloud = helper.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wordcloud)
        ax.axis('off')
        st.pyplot(fig)

        st.title("Most Common Words")
        most_common_df = helper.most_common_words(selected_user, df)
        
        fig, ax = plt.subplots()
        ax.barh(most_common_df[0], most_common_df[1],color='red')
        plt.xticks(rotation=45, ha='right')
        st.pyplot(fig)

        st.title("Emoji Analysis")
        emoji_df = helper.emoji_helper(selected_user, df)

        col1, col2  = st.columns(2)

        with col1:
            st.dataframe(emoji_df)

        with col2:
            fig, ax = plt.subplots()
            ax.pie(emoji_df['Count'], labels=emoji_df['Emoji'])
            st.pyplot(fig)