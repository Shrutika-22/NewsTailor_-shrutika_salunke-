"""
Generate 10,000 synthetic news articles with realistic content.
Uses Faker library + predefined templates for realistic articles.
"""
import json
import os
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "articles.json")

CATEGORIES = ["politics", "technology", "sports", "health", "science", "business", "entertainment"]

POLITICAL_LEANS = ["left", "center-left", "center", "center-right", "right"]

SOURCES = [
    "BBC News", "CNN", "Fox News", "Reuters", "Associated Press",
    "The New York Times", "The Washington Post", "The Guardian",
    "Al Jazeera", "NPR", "Bloomberg", "CNBC", "TechCrunch",
    "Wired", "The Verge", "ESPN", "Sky Sports", "Nature",
    "Scientific American", "The Economist",
]

SOURCE_LEAN_MAP = {
    "BBC News": "center",
    "CNN": "center-left",
    "Fox News": "right",
    "Reuters": "center",
    "Associated Press": "center",
    "The New York Times": "center-left",
    "The Washington Post": "center-left",
    "The Guardian": "left",
    "Al Jazeera": "center-left",
    "NPR": "center-left",
    "Bloomberg": "center",
    "CNBC": "center-right",
    "TechCrunch": "center",
    "Wired": "center-left",
    "The Verge": "center",
    "ESPN": "center",
    "Sky Sports": "center",
    "Nature": "center",
    "Scientific American": "center",
    "The Economist": "center-right",
}

TITLE_TEMPLATES = {
    "politics": [
        "New {policy} Policy Sparks Debate Among Lawmakers in {country}",
        "{country} Elections: {person} Takes Surprising Lead in Polls",
        "Government Announces Major {policy} Reform Package",
        "Senate Passes Landmark {policy} Bill After Months of Negotiation",
        "Diplomatic Tensions Rise Between {country} and {country2} Over {topic}",
        "Opposition Leader Challenges {policy} Direction of Current Administration",
        "Voters Express Concerns Over {topic} Ahead of Upcoming Elections",
        "Political Analysts Predict Shift in {country} Foreign Policy",
        "Controversial {policy} Proposal Faces Bipartisan Criticism",
        "{person} Announces Presidential Campaign with Focus on {topic}",
    ],
    "technology": [
        "Revolutionary {tech} Breakthrough Could Transform {industry}",
        "{company} Unveils Next-Generation {tech} Platform",
        "AI-Powered {tech} System Achieves New Performance Milestone",
        "Cybersecurity Experts Warn of Emerging {tech} Vulnerabilities",
        "Startup Raises ${amount}M to Develop {tech} Solutions",
        "{company} Partners with {company2} on Groundbreaking {tech} Initiative",
        "New {tech} Standard Promises Faster and More Secure Connectivity",
        "Tech Industry Leaders Debate Future of {tech} Regulation",
        "Open-Source {tech} Project Gains Massive Community Support",
        "Quantum Computing Advances Bring {tech} Applications Closer to Reality",
    ],
    "sports": [
        "{team} Clinches Championship Title in Thrilling Final Match",
        "{person} Sets New World Record in {sport} Competition",
        "Underdog {team} Stuns Favorites with Dramatic Comeback Victory",
        "Major {sport} League Announces Expansion to New Markets",
        "Injury Concerns Cloud {person}'s Participation in Upcoming {sport} Event",
        "{team} Signs Star Player {person} in Record-Breaking Deal",
        "International {sport} Federation Introduces New Tournament Format",
        "Youth {sport} Programs See Surge in Participation Nationwide",
        "Legendary Coach Announces Retirement After Decades with {team}",
        "Olympic Committee Reveals Host City for Upcoming {sport} Games",
    ],
    "health": [
        "Breakthrough Treatment Shows Promise for {disease} Patients",
        "Study Reveals Surprising Link Between {topic} and Heart Health",
        "WHO Launches Global Initiative to Combat {disease}",
        "Researchers Develop New Vaccine Approach Targeting {disease}",
        "Mental Health Awareness Campaign Gains Momentum Across {country}",
        "Nutritional Study Challenges Previous Assumptions About {topic}",
        "Hospital Systems Adopt AI Technology to Improve {topic} Outcomes",
        "Public Health Officials Address Rising Concerns Over {disease}",
        "Exercise Study Shows Unexpected Benefits for {topic} Management",
        "Genetic Research Opens New Pathways for {disease} Treatment",
    ],
    "science": [
        "Astronomers Discover {count} New Exoplanets in Habitable Zone",
        "Climate Research Reveals Alarming Trends in {topic} Patterns",
        "Marine Biologists Identify New Species in {location} Deep Waters",
        "Particle Physics Experiment Yields Unexpected Results in {topic}",
        "Archaeological Discovery in {location} Rewrites Ancient History",
        "Materials Scientists Create Revolutionary {topic} Compound",
        "Space Agency Announces Mission to Explore {location}",
        "Neuroscience Study Reveals New Insights Into {topic} Processing",
        "Conservation Efforts Show Progress for Endangered {topic} Species",
        "Geological Survey Uncovers Evidence of Ancient {topic} Activity",
    ],
    "business": [
        "{company} Reports Record Quarterly Earnings Beating Expectations",
        "Global Markets React to {country} Economic Policy Shift",
        "Startup Ecosystem in {location} Attracts Massive Investment Wave",
        "{company} Announces Merger with {company2} in ${amount}B Deal",
        "Supply Chain Disruptions Impact {industry} Sector Worldwide",
        "Central Bank Adjusts Interest Rates Amid {topic} Concerns",
        "Real Estate Market Shows Signs of {topic} in Major Cities",
        "{company} Expands Operations to {country} with New Headquarters",
        "Industry Leaders Gather at Summit to Discuss {topic} Strategies",
        "Retail Sector Embraces Digital Transformation with {tech} Solutions",
    ],
    "entertainment": [
        "Blockbuster Film '{title}' Breaks Opening Weekend Box Office Records",
        "Music Festival Announces Star-Studded Lineup for {year} Season",
        "Streaming Platform {company} Reaches {count} Million Subscribers",
        "Award-Winning Director Reveals Details of Upcoming {genre} Film",
        "Celebrity {person} Launches New {topic} Venture to Critical Acclaim",
        "Television Series '{title}' Renewed for Multiple Seasons",
        "Gaming Industry Revenue Surpasses Traditional Entertainment Sectors",
        "Art Exhibition in {location} Draws Record International Attendance",
        "Podcast Market Explodes as Creators Explore {topic} Content",
        "Virtual Reality Experience Transforms Live {genre} Performances",
    ],
}

FILL_DATA = {
    "policy": ["immigration", "healthcare", "education", "tax", "infrastructure", "climate", "defense", "trade", "privacy", "energy"],
    "country": ["United States", "United Kingdom", "Germany", "Japan", "India", "Brazil", "France", "Australia", "Canada", "South Korea"],
    "country2": ["China", "Russia", "Iran", "Mexico", "Turkey", "Saudi Arabia", "Nigeria", "Indonesia", "Pakistan", "Egypt"],
    "person": [fake.name() for _ in range(50)],
    "topic": ["economic growth", "national security", "climate change", "public health", "digital privacy", "social justice", "innovation", "sustainability", "globalization", "workforce development"],
    "tech": ["artificial intelligence", "blockchain", "quantum computing", "5G networking", "autonomous vehicle", "cloud computing", "edge computing", "IoT", "cybersecurity", "machine learning"],
    "company": ["TechCorp", "InnovateLabs", "DataDynamo", "CloudFirst", "NeuralNet Inc", "QuantumLeap", "CyberShield", "GreenTech", "MetaVision", "ByteWorks"],
    "company2": ["AlphaAI", "BetaSoft", "GammaCloud", "DeltaData", "EpsilonTech", "ZetaNetworks", "ThetaRobotics", "IotaMedia", "KappaHealth", "LambdaFinance"],
    "industry": ["healthcare", "finance", "manufacturing", "education", "transportation", "agriculture", "retail", "energy", "telecommunications", "real estate"],
    "amount": ["50", "100", "250", "500", "750", "1.2", "2.5", "3.8", "5", "10"],
    "team": ["Thunder Hawks", "Golden Eagles", "Silver Sharks", "Iron Wolves", "Crystal Falcons", "Midnight Ravens", "Solar Lions", "Storm Dragons", "Arctic Tigers", "Blazing Phoenix"],
    "sport": ["football", "basketball", "tennis", "cricket", "swimming", "athletics", "baseball", "soccer", "rugby", "hockey"],
    "disease": ["Alzheimer's", "diabetes", "cardiovascular disease", "respiratory illness", "autoimmune disorders", "neurological conditions", "infectious disease", "rare genetic disorders", "chronic pain", "metabolic syndrome"],
    "count": ["7", "12", "23", "45", "100", "150", "200", "500", "1000", "50"],
    "location": ["Pacific Ocean", "Amazon Rainforest", "Sahara Desert", "Arctic Region", "Mediterranean", "Himalayan Foothills", "Great Barrier Reef", "African Savanna", "Siberian Tundra", "Southeast Asia"],
    "title": ["The Last Horizon", "Digital Awakening", "Echoes of Tomorrow", "The Silent Code", "Crimson Tide Rising", "Beyond the Stars", "Shadow Networks", "The Glass Garden", "Eternal Flame", "Midnight Sun"],
    "genre": ["sci-fi", "drama", "comedy", "thriller", "documentary", "action", "horror", "animation", "fantasy", "musical"],
    "year": ["2024", "2025", "2026"],
}

BODY_TEMPLATES = {
    "politics": [
        "In a significant development in {country} politics, lawmakers have engaged in intense debate over the proposed {policy} reforms. The legislation, which has been in development for several months, aims to address longstanding concerns about {topic} and its impact on citizens across the nation. Political analysts suggest this could be the most consequential piece of legislation in recent memory.\n\nThe proposed changes have drawn both praise and criticism from across the political spectrum. Supporters argue that the reforms are long overdue and will bring much-needed modernization to {topic} policy. Critics, however, warn that the measures could have unintended consequences and have called for more thorough review before implementation.\n\nAs the debate continues, public opinion polls indicate a divided electorate. Grassroots organizations on both sides have mobilized their supporters, with demonstrations planned in several major cities. The outcome of this legislative battle could have far-reaching implications for the upcoming election cycle and the broader political landscape.",
    ],
    "technology": [
        "The technology landscape is witnessing a remarkable transformation with the latest developments in {tech}. Industry leaders and researchers have achieved breakthroughs that were considered impossible just a few years ago, opening up new possibilities across {industry} and beyond. The convergence of {tech} with existing technologies promises to reshape how businesses and consumers interact with digital systems.\n\nExperts in the field point to several key factors driving this rapid advancement. Increased computational power, larger datasets, and novel algorithmic approaches have combined to accelerate progress significantly. Companies like {company} are investing heavily in research and development, recognizing the enormous potential of {tech} to create competitive advantages and new revenue streams.\n\nLooking ahead, analysts predict that the impact of {tech} will extend far beyond the technology sector. Healthcare, education, transportation, and manufacturing are just a few of the industries poised for disruption. However, experts also caution that careful attention must be paid to ethical considerations, data privacy, and the potential displacement of traditional jobs as these technologies mature.",
    ],
    "sports": [
        "The sporting world was electrified today as {team} delivered a performance for the ages in what many are calling one of the greatest matches in {sport} history. The competition, which drew millions of viewers worldwide, showcased extraordinary athleticism and determination from all participants, with the outcome remaining uncertain until the final moments.\n\nThe match featured several turning points that kept fans on the edge of their seats. After falling behind early, the eventual winners mounted a spectacular comeback, demonstrating the mental fortitude and technical skill that have become hallmarks of their playing style. Key contributions from several standout players proved decisive in swinging the momentum.\n\nThe victory carries significant implications for the remainder of the season, with playoff positions and championship aspirations now recalculated across the league. Coaches and players alike praised the quality of the competition, while fans took to social media to share their excitement. The result has also sparked discussions about potential changes to team rosters and strategies going forward.",
    ],
    "health": [
        "Medical researchers have announced a significant breakthrough in the understanding and treatment of {disease}, offering new hope to millions of patients worldwide. The findings, published in a leading medical journal, describe a novel approach that targets the underlying mechanisms of the condition rather than merely addressing symptoms. Clinical trials have shown promising results with minimal side effects.\n\nThe research team, which includes scientists from multiple institutions across {country}, spent years developing and refining their approach. Their methodology combines advanced genomic analysis with innovative therapeutic techniques, representing a paradigm shift in how {disease} is understood and treated. Initial patient outcomes have exceeded expectations, with measurable improvements observed within weeks of beginning treatment.\n\nPublic health experts have welcomed the findings, noting the enormous potential impact on healthcare systems worldwide. However, they also emphasize that further studies are needed before the treatment can be widely adopted. Regulatory agencies are expected to review the data in the coming months, with the possibility of expedited approval given the significant unmet medical need.",
    ],
    "science": [
        "Scientists have made a groundbreaking discovery that could fundamentally alter our understanding of {topic}. The research, conducted by an international team of experts working at facilities in {location}, has produced data that challenges existing theoretical models and suggests entirely new avenues for investigation. The implications of these findings extend across multiple scientific disciplines.\n\nThe discovery was made possible by advances in instrumentation and computational methods that allowed researchers to observe phenomena at unprecedented levels of detail. The team used sophisticated equipment to collect and analyze data over an extended period, employing cutting-edge analytical techniques to extract meaningful patterns from vast amounts of raw information.\n\nThe scientific community has responded with a mixture of excitement and careful skepticism, as is appropriate for findings of this magnitude. Independent teams are already working to replicate the results, while theorists are developing new models to account for the unexpected observations. If confirmed, this discovery could open up entirely new fields of research and potentially lead to practical applications that benefit society.",
    ],
    "business": [
        "In a development that has sent ripples through global financial markets, {company} has announced results that have significantly exceeded analyst expectations, signaling strong performance in the {industry} sector. The company's strategic initiatives, particularly its investments in {tech} and expansion into new markets, appear to be paying dividends as reflected in the latest quarterly figures.\n\nMarket analysts attribute the strong performance to several key factors, including effective cost management, successful product launches, and growing demand in emerging markets. The company's CEO highlighted the role of innovation and strategic partnerships in driving growth, noting that the organization is well-positioned to capitalize on evolving market trends and consumer expectations.\n\nThe results have implications beyond the individual company, with industry observers noting broader trends of consolidation and digital transformation across the {industry} sector. Investors have responded positively, though some analysts urge caution given the uncertain macroeconomic environment. The company's forward guidance suggests continued confidence in its strategic direction, with additional investments planned in technology and workforce development.",
    ],
    "entertainment": [
        "The entertainment industry is buzzing with excitement following major developments that are reshaping the cultural landscape. From groundbreaking productions to innovative distribution strategies, creators and studios are pushing boundaries and finding new ways to engage audiences worldwide. The latest developments signal a shift in how content is produced, distributed, and consumed across multiple platforms.\n\nIndustry insiders point to the convergence of technology and creativity as a driving force behind the current wave of innovation. Streaming platforms, virtual reality experiences, and interactive content are creating new opportunities for storytelling that were previously unimaginable. This has opened doors for diverse voices and perspectives, enriching the entertainment ecosystem with fresh narratives and artistic approaches.\n\nAs the industry evolves, questions about sustainability, fair compensation for creators, and the role of artificial intelligence in content production have become increasingly important talking points. Major industry gatherings and award ceremonies have begun addressing these issues, recognizing that the choices made today will shape the future of entertainment for generations to come.",
    ],
}

TAGS = {
    "politics": ["government", "policy", "elections", "democracy", "legislation", "diplomacy", "reform", "bipartisan", "congress", "parliament"],
    "technology": ["AI", "innovation", "startups", "cybersecurity", "cloud", "data", "automation", "software", "hardware", "digital"],
    "sports": ["championship", "athletics", "competition", "fitness", "tournament", "league", "training", "performance", "records", "sportsmanship"],
    "health": ["wellness", "medicine", "research", "treatment", "prevention", "nutrition", "mental-health", "fitness", "clinical-trials", "public-health"],
    "science": ["research", "discovery", "space", "climate", "biology", "physics", "chemistry", "environment", "innovation", "exploration"],
    "business": ["markets", "finance", "investing", "entrepreneurship", "economy", "growth", "strategy", "merger", "startup", "IPO"],
    "entertainment": ["movies", "music", "streaming", "gaming", "celebrity", "awards", "TV-shows", "festivals", "art", "culture"],
}


def fill_template(template: str) -> str:
    result = template
    for key, values in FILL_DATA.items():
        placeholder = "{" + key + "}"
        while placeholder in result:
            result = result.replace(placeholder, random.choice(values), 1)
    return result


def generate_article(index: int) -> dict:
    category = random.choice(CATEGORIES)
    source = random.choice(SOURCES)

    title_template = random.choice(TITLE_TEMPLATES[category])
    title = fill_template(title_template)

    body_template = random.choice(BODY_TEMPLATES[category])
    body = fill_template(body_template)

    if category == "politics":
        political_lean = random.choice(["left", "center-left", "center-right", "right"])
    else:
        political_lean = SOURCE_LEAN_MAP.get(source, "center")

    days_ago = random.randint(0, 730)
    published_at = datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))

    num_tags = random.randint(2, 5)
    article_tags = random.sample(TAGS[category], min(num_tags, len(TAGS[category])))

    engagement = random.randint(-20, 500)
    views = random.randint(50, 50000)

    summary = body[:200].rsplit(" ", 1)[0] + "..."

    article = {
        "articleId": f"art_{index:05d}",
        "title": title,
        "body": body,
        "summary": summary,
        "source": source,
        "url": f"https://news.example.com/articles/art_{index:05d}",
        "imageUrl": f"https://picsum.photos/seed/art{index}/800/400",
        "publishedAt": published_at.isoformat(),
        "category": category,
        "politicalLean": political_lean,
        "ldaTopics": [],
        "embeddingId": index,
        "tags": article_tags,
        "engagementScore": engagement,
        "viewCount": views,
        "createdAt": datetime.utcnow().isoformat(),
    }
    return article


def main():
    num_articles = 10000
    print(f"Generating {num_articles} synthetic news articles...")

    articles = []
    for i in range(num_articles):
        article = generate_article(i)
        articles.append(article)
        if (i + 1) % 1000 == 0:
            print(f"  Generated {i + 1}/{num_articles} articles...")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)

    print(f"\nDataset saved to {OUTPUT_PATH}")
    print(f"Total articles: {len(articles)}")

    cat_counts = {}
    lean_counts = {}
    for a in articles:
        cat_counts[a["category"]] = cat_counts.get(a["category"], 0) + 1
        lean_counts[a["politicalLean"]] = lean_counts.get(a["politicalLean"], 0) + 1

    print("\nCategory distribution:")
    for cat, count in sorted(cat_counts.items()):
        print(f"  {cat}: {count}")

    print("\nPolitical lean distribution:")
    for lean, count in sorted(lean_counts.items()):
        print(f"  {lean}: {count}")


if __name__ == "__main__":
    main()
