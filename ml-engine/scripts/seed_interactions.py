"""
Seed fake user interactions for training the collaborative filter.
Creates 500 users with 20-100 interactions each.
Saves to MongoDB and a local interactions.json backup.
"""
import json
import os
import random
from datetime import datetime, timedelta
from faker import Faker
from bson import ObjectId

fake = Faker()
Faker.seed(123)
random.seed(123)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ARTICLES_PATH = os.path.join(DATA_DIR, "articles.json")
INTERACTIONS_PATH = os.path.join(DATA_DIR, "interactions.json")
NUM_USERS = 500
MIN_INTERACTIONS = 20
MAX_INTERACTIONS = 100

CATEGORIES = ["politics", "technology", "sports", "health", "science", "business", "entertainment"]


def generate_user(idx: int) -> dict:
    preferred_topics = random.sample(CATEGORIES, k=random.randint(1, 4))
    political_options = ["left", "center-left", "center", "center-right", "right"]

    return {
        "_id": str(ObjectId()),
        "username": f"user_{idx:04d}",
        "email": f"user_{idx:04d}@example.com",
        "passwordHash": "$2b$10$dummyhashforseeddataxxxxxxxxxxxxxxxxxxxxxxxxxx",
        "createdAt": (datetime.utcnow() - timedelta(days=random.randint(30, 365))).isoformat(),
        "updatedAt": datetime.utcnow().isoformat(),
        "preferences": {
            "topics": preferred_topics,
            "sources": random.sample([
                "BBC News", "CNN", "Fox News", "Reuters", "The New York Times",
                "The Guardian", "Bloomberg", "TechCrunch", "ESPN", "NPR",
            ], k=random.randint(1, 4)),
            "politicalLean": random.choice(political_options),
        },
        "interactionCount": 0,
        "coldStartComplete": True,
        "weights": {
            "cfWeight": round(random.uniform(0.5, 0.8), 2),
            "cbfWeight": round(random.uniform(0.2, 0.5), 2),
        },
        "lastActive": datetime.utcnow().isoformat(),
    }


def main():
    print(f"Loading articles from {ARTICLES_PATH}...")
    with open(ARTICLES_PATH, "r", encoding="utf-8") as f:
        articles = json.load(f)
    print(f"Loaded {len(articles)} articles.")

    article_by_category = {}
    for a in articles:
        cat = a["category"]
        if cat not in article_by_category:
            article_by_category[cat] = []
        article_by_category[cat].append(a["articleId"])

    all_article_ids = [a["articleId"] for a in articles]

    print(f"Generating {NUM_USERS} users with interactions...")
    users = []
    all_interactions = []

    for i in range(NUM_USERS):
        user = generate_user(i)
        user_id = user["_id"]
        preferred_topics = user["preferences"]["topics"]

        num_interactions = random.randint(MIN_INTERACTIONS, MAX_INTERACTIONS)
        user["interactionCount"] = num_interactions

        preferred_pool = []
        for topic in preferred_topics:
            preferred_pool.extend(article_by_category.get(topic, []))

        interacted_articles = set()

        for j in range(num_interactions):
            if random.random() < 0.7 and preferred_pool:
                article_id = random.choice(preferred_pool)
            else:
                article_id = random.choice(all_article_ids)

            while article_id in interacted_articles:
                article_id = random.choice(all_article_ids)

            interacted_articles.add(article_id)

            if random.random() < 0.6:
                vote = 1
            elif random.random() < 0.5:
                vote = -1
            else:
                vote = 0

            days_ago = random.randint(0, 180)
            timestamp = datetime.utcnow() - timedelta(
                days=days_ago,
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
            )

            interaction = {
                "userId": user_id,
                "articleId": article_id,
                "vote": vote,
                "timestamp": timestamp.isoformat(),
                "sessionId": f"sess_{fake.uuid4()[:8]}",
                "readDuration": round(random.uniform(5, 300), 1),
                "source": random.choice(["feed", "search", "trending"]),
            }
            all_interactions.append(interaction)

        users.append(user)

        if (i + 1) % 100 == 0:
            print(f"  Generated {i + 1}/{NUM_USERS} users...")

    total_interactions = len(all_interactions)
    positive = sum(1 for i in all_interactions if i["vote"] == 1)
    negative = sum(1 for i in all_interactions if i["vote"] == -1)
    views = sum(1 for i in all_interactions if i["vote"] == 0)

    print(f"\nTotal interactions: {total_interactions}")
    print(f"  Likes (+1): {positive}")
    print(f"  Dislikes (-1): {negative}")
    print(f"  Views (0): {views}")

    seed_data = {
        "users": users,
        "interactions": all_interactions,
    }

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(INTERACTIONS_PATH, "w", encoding="utf-8") as f:
        json.dump(seed_data, f, indent=2, ensure_ascii=False)
    print(f"\nSeed data saved to {INTERACTIONS_PATH}")

    try:
        from pymongo import MongoClient
        mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/newstailor")
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client["newstailor"]

        print("\nSeeding MongoDB...")

        print("  Inserting users...")
        user_docs = []
        user_id_map = {}
        for u in users:
            from datetime import datetime as dt
            doc = {
                "username": u["username"],
                "email": u["email"],
                "passwordHash": u["passwordHash"],
                "createdAt": datetime.fromisoformat(u["createdAt"]),
                "updatedAt": datetime.fromisoformat(u["updatedAt"]),
                "preferences": u["preferences"],
                "interactionCount": u["interactionCount"],
                "coldStartComplete": u["coldStartComplete"],
                "weights": u["weights"],
                "lastActive": datetime.fromisoformat(u["lastActive"]),
            }
            result = db.users.insert_one(doc)
            user_id_map[u["_id"]] = result.inserted_id

        print(f"  Inserted {len(users)} users.")

        print("  Inserting articles...")
        for a in articles:
            a_doc = dict(a)
            if "publishedAt" in a_doc and isinstance(a_doc["publishedAt"], str):
                a_doc["publishedAt"] = datetime.fromisoformat(a_doc["publishedAt"])
            if "createdAt" in a_doc and isinstance(a_doc["createdAt"], str):
                a_doc["createdAt"] = datetime.fromisoformat(a_doc["createdAt"])
            try:
                db.articles.update_one(
                    {"articleId": a_doc["articleId"]},
                    {"$set": a_doc},
                    upsert=True,
                )
            except Exception:
                pass
        print(f"  Upserted {len(articles)} articles.")

        article_oid_map = {}
        for art in db.articles.find({}, {"articleId": 1}):
            article_oid_map[art["articleId"]] = art["_id"]

        print("  Inserting interactions...")
        interaction_docs = []
        for inter in all_interactions:
            user_oid = user_id_map.get(inter["userId"])
            article_oid = article_oid_map.get(inter["articleId"])
            if user_oid and article_oid:
                interaction_docs.append({
                    "userId": user_oid,
                    "articleId": article_oid,
                    "vote": inter["vote"],
                    "timestamp": datetime.fromisoformat(inter["timestamp"]),
                    "sessionId": inter["sessionId"],
                    "readDuration": inter["readDuration"],
                    "source": inter["source"],
                })

        if interaction_docs:
            batch_size = 1000
            for i in range(0, len(interaction_docs), batch_size):
                batch = interaction_docs[i:i + batch_size]
                try:
                    db.interactions.insert_many(batch, ordered=False)
                except Exception as e:
                    logger_count = len(batch)
                    print(f"    Some duplicates in batch (expected): processed {logger_count}")

        print(f"  Inserted {len(interaction_docs)} interactions.")

        print("\nMongoDB seeding complete!")
        client.close()

    except Exception as e:
        print(f"\nMongoDB not available ({e}). Data saved to JSON only.")
        print("You can import later when MongoDB is running.")


if __name__ == "__main__":
    main()
