import pyodbc
from textblob import TextBlob
import matplotlib.pyplot as plt

#Connect to SQL Server
conn = pyodbc.connect(
    'DRIVER={SQL Server};'
    'SERVER=LAPTOP-I0M119CN;'  
    'DATABASE=feedback_db;'
    'Trusted_Connection=yes;'
)

cursor = conn.cursor()


#Collect Feedback from User

negative_count = 0
NEGATIVE_THRESHOLD = 2

print("🔷 Customer Feedback Collector (type 'stop' as name to exit)\n")

while True:
    name = input("Enter customer name: ")
    if name.lower() == 'stop':
        break

    feedback = input("Enter feedback: ")

    # Analyze Sentiment
    polarity = TextBlob(feedback).sentiment.polarity
    sentiment = "positive" if polarity >= 0 else "negative"

    if sentiment == "negative":
        negative_count += 1

    # Insert into SQL Server table
    cursor.execute("""
        INSERT INTO feedback (customer_name, feedback_text, sentiment)
        VALUES (?, ?, ?)
    """, (name, feedback, sentiment))
    conn.commit()

    print(f"✅ Sentiment recorded as: {sentiment.upper()} (score: {polarity})\n")


#Feedback Summary

print("\n--- Feedback Summary ---")
cursor.execute("SELECT sentiment, COUNT(*) FROM feedback GROUP BY sentiment")
rows = cursor.fetchall()

labels = []
counts = []

for row in rows:
    sentiment_type = row[0].capitalize()
    count = row[1]
    print(f"{sentiment_type} feedbacks: {count}")
    labels.append(sentiment_type)
    counts.append(count)


# Alert Logic

if negative_count >= NEGATIVE_THRESHOLD:
    print("\n⚠️ ALERT: Too many negative feedbacks! Investigate immediately.\n")
else:
    print("\n✅ Feedback is mostly positive.\n")


# Show Pie Chart (matplotlib)

colors = ['green', 'red'] if 'Negative' in labels else ['green']

plt.figure(figsize=(6,6))
plt.pie(counts, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
plt.title("Customer Feedback Sentiment Distribution")
plt.axis('equal')  # Keeps pie chart circular
plt.show()


#Clean up

cursor.close()
conn.close()
